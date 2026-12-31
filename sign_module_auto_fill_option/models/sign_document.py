# -*- coding: utf-8 -*-

import io
import base64
import logging

from odoo import models
from odoo.exceptions import ValidationError
from odoo.tools.pdf import PdfFileReader, PdfFileWriter, PdfReadError, reshape_text

from PIL import UnidentifiedImageError
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

_logger = logging.getLogger(__name__)


class SignDocument(models.Model):
    _inherit = 'sign.document'

    def render_document_with_items(self, signed_values=None, values_dict=None, final_log_hash=None):
        """
        Override to fix checkbox rendering in the downloaded PDF.

        In the original implementation the outer rectangle is **always** drawn for
        every checkbox item (even when it is checked), which is inconsistent with the
        HTML preview where only the ☑ character is shown (no outer box).

        Fix: when the checkbox value is ``'on'`` we skip the ``can.rect()`` call so
        that only the checkmark bezier curve is drawn, exactly mirroring the preview.
        When the value is anything other than ``'on'`` the empty outer box is still
        rendered (unchanged behaviour for unchecked items).
        """
        self.ensure_one()
        items_by_page = self._get_sign_items_by_page()
        if not signed_values or not values_dict:
            signed_values, values_dict = self._get_preview_values()
        try:
            old_pdf = PdfFileReader(io.BytesIO(self.attachment_id.raw), strict=False)
            old_pdf.getNumPages()
        except (ValueError, PdfReadError):
            raise ValidationError(self.env._("ERROR: Invalid PDF file!"))
        if old_pdf.isEncrypted:
            return

        font = self._get_font()
        normalFontSize = self._get_normal_font_size()

        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=self._get_page_size(old_pdf))

        for p in range(0, old_pdf.getNumPages()):
            page = old_pdf.getPage(p)
            width = float(abs(page.mediaBox.getWidth()))
            height = float(abs(page.mediaBox.getHeight()))

            if final_log_hash:
                can.setFont(font, height * 0.01)
                ref_text = f"Signature: {final_log_hash}"
                can.drawCentredString(width / 3, height - 15, ref_text)

            rotation = page.get('/Rotate', 0)
            if rotation and isinstance(rotation, int):
                can.rotate(rotation)
                if rotation == 90:
                    width, height = height, width
                    can.translate(0, -height)
                elif rotation == 180:
                    can.translate(-width, -height)
                elif rotation == 270:
                    width, height = height, width
                    can.translate(-width, 0)

            items = items_by_page.get(p + 1, [])
            for item in items:
                value_dict = signed_values.get(item.id)
                if not value_dict:
                    continue
                value = value_dict['value']
                frame = value_dict['frame']
                if frame:
                    try:
                        image_reader = ImageReader(io.BytesIO(base64.b64decode(frame[frame.find(',') + 1:])))
                    except UnidentifiedImageError:
                        raise ValidationError(self.env._("There was an issue downloading your document. Please contact an administrator."))
                    from odoo.addons.sign.models.sign_document import _fix_image_transparency
                    _fix_image_transparency(image_reader._image)
                    can.drawImage(
                        image_reader,
                        width * item.posX,
                        height * (1 - item.posY - item.height),
                        width * item.width,
                        height * item.height,
                        'auto',
                        True
                    )

                if item.type_id.item_type == "text":
                    value = reshape_text(value)
                    can.setFont(font, height * item.height * 0.8)
                    if item.alignment == "left":
                        can.drawString(width * item.posX, height * (1 - item.posY - item.height * 0.9), value)
                    elif item.alignment == "right":
                        can.drawRightString(width * (item.posX + item.width), height * (1 - item.posY - item.height * 0.9), value)
                    else:
                        can.drawCentredString(width * (item.posX + item.width / 2), height * (1 - item.posY - item.height * 0.9), value)

                elif item.type_id.item_type == "selection":
                    text = ""
                    for option in item.option_ids:
                        if option.id == int(value):
                            text = option.value
                    font_size = height * normalFontSize * 0.8
                    string_width = stringWidth(text, font, font_size)
                    para = Paragraph(text, ParagraphStyle(name='Selection Paragraph', fontName=font, fontSize=font_size, leading=12))
                    posX = width * (item.posX + item.width * 0.5) - string_width // 2
                    posY = height * (1 - item.posY - item.height * 0.5) - para.wrap(width, height)[1] // 2
                    para.drawOn(can, posX, posY)

                elif item.type_id.item_type in ["textarea", "stamp"]:
                    if item.type_id.item_type == "textarea":
                        font_size = height * (item.height * 0.25) * 0.8
                        line_height_unit = item.height * 0.25
                    else:
                        font_size = height * normalFontSize * 0.8
                        line_height_unit = normalFontSize
                    can.setFont(font, font_size)
                    lines = value.split('\n')
                    y = (1 - item.posY)
                    for line in lines:
                        empty_space = width * item.width - can.stringWidth(line, font, font_size)
                        x_shift = 0
                        if item.alignment == 'center':
                            x_shift = empty_space / 2
                        elif item.alignment == 'right':
                            x_shift = empty_space
                        y -= line_height_unit * 0.9
                        line = reshape_text(line)
                        can.drawString(width * item.posX + x_shift, height * y, line)
                        y -= line_height_unit * 0.1

                    if item.type_id.item_type == "stamp":
                        padding = 5
                        itemW, itemH = item.width * width, item.height * height
                        itemX, itemY = item.posX * width, (1 - item.posY) * height
                        can.setLineWidth(1.2)
                        can.setStrokeColorRGB(0, 0, 139 / 255)
                        can.rect(itemX - padding, itemY - itemH - padding, itemW + (2 * padding), itemH + (2 * padding), stroke=1, fill=0)

                elif item.type_id.item_type == "checkbox":
                    itemW, itemH = item.width * width, item.height * height
                    itemX, itemY = item.posX * width, (1 - item.posY) * height
                    meanSize = (itemW + itemH) // 2
                    if value == 'on':
                        # Checked: draw a proper straight-line tick (✓) — no curves, no outer box.
                        can.setLineWidth(max(meanSize // 20, 1))
                        # Short left leg: top-left area down to the bottom pivot point
                        can.line(
                            itemX + 0.15 * itemW, itemY - 0.55 * itemH,
                            itemX + 0.38 * itemW, itemY - 0.82 * itemH,
                        )
                        # Long right leg: from bottom pivot up to top-right
                        can.line(
                            itemX + 0.38 * itemW, itemY - 0.82 * itemH,
                            itemX + 0.85 * itemW, itemY - 0.15 * itemH,
                        )
                    # Unchecked (value != 'on'): draw nothing — no outer box in downloaded PDF.

                elif item.type_id.item_type == "radio":
                    x = width * item.posX
                    y = height * (1 - item.posY)
                    w = item.width * width
                    h = item.height * height
                    c_x = x + w * 0.5
                    c_y = y - h * 0.5
                    can.circle(c_x, c_y, h * 0.5)
                    if value == "on":
                        can.circle(x_cen=c_x, y_cen=c_y, r=h * 0.5 * 0.75, fill=1)

                elif item.type_id.item_type == "signature" or item.type_id.item_type == "initial":
                    try:
                        image_reader = ImageReader(io.BytesIO(base64.b64decode(value[value.find(',') + 1:])))
                    except UnidentifiedImageError:
                        raise ValidationError(self.env._("There was an issue downloading your document. Please contact an administrator."))
                    from odoo.addons.sign.models.sign_document import _fix_image_transparency
                    _fix_image_transparency(image_reader._image)
                    can.drawImage(image_reader, width * item.posX, height * (1 - item.posY - item.height), width * item.width, height * item.height, 'auto', True)

                elif item.type_id.item_type == "strikethrough" and value == "striked":
                    x = width * item.posX
                    y = height * (1 - item.posY)
                    w = item.width * width
                    h = item.height * height
                    can.line(x, y - 0.5 * h, x + w, y - 0.5 * h)

            can.showPage()

        can.save()

        item_pdf = PdfFileReader(packet)
        new_pdf = PdfFileWriter()

        for p in range(0, old_pdf.getNumPages()):
            page = old_pdf.getPage(p)
            page.mergePage(item_pdf.getPage(p))
            new_pdf.addPage(page)

        output = io.BytesIO()
        try:
            new_pdf.write(output)
        except PdfReadError:
            raise ValidationError(self.env._("There was an issue downloading your document. Please contact an administrator."))

        return output
