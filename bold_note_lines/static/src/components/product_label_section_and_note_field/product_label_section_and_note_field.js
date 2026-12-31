import {
    ProductLabelSectionAndNoteField,
    productLabelSectionAndNoteField,
} from "@account/components/product_label_section_and_note_field/product_label_section_and_note_field";
import { patch } from "@web/core/utils/patch";

patch(ProductLabelSectionAndNoteField.prototype, {

//     get sectionAndNoteClasses() {
//         if (this.isSection()) {
//             return "fw-bold";
//         } else if (this.isNote()) {
//             return "fw-bold";
// //            return "fst-italic";
//         }
//         return "";
//     }
    get sectionAndNoteClasses() {
        return {
            "fw-bolder": this.isSection,
            "fw-bold": this.isSubSection,
        };
    }



    })

