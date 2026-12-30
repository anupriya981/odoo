.. image:: https://img.shields.io/badge/license-OPL--1-red.svg
    :target: https://www.odoo.com/documentation/19.0/legal/licenses.html
    :alt: License: OPL-1

Education ERP — Examinations
=============================
* education.exam: Exam scheduling, state machine
  (draft→scheduled→ongoing→published→closed).
* education.exam.paper: Subject schedule lines with date, time, hall, marks.
* education.exam.seating: Auto-assign hall + seat from enrolled students.
* education.exam.invigilator: Faculty assigned to halls per exam date.
* education.exam.result: Mark entry with percentage, grade (A+–F), pass/fail, rank.
* education.exam.result.history: Full audit log of every marks change.
* Re-evaluation wizard: Request re-check, resets result to draft.
* Admit Card QWeb PDF: Student name, roll no, schedule, hall, seat, rules.
* Bulk Mark Entry wizard: Enter all students' marks for one subject at once.
* Mark Sheet / Progress Card QWeb PDF: All subjects, marks, grades, rank.
* Unit tests covering all the above.

Configuration
=============
No additional configuration is required for this module.

Company
-------
* `Cybrosys Techno Solutions <https://cybrosys.com/>`__

License
-------
Open Public License , Version 1 (OPL-1).
(https://www.odoo.com/documentation/19.0/legal/licenses.html)

Credits
=======
Developer: Sayyid Jahfar Ibinu Muhammed,
Contact: odoo@cybrosys.com

Contacts
--------
* Mail Contact : odoo@cybrosys.com
* Website : https://cybrosys.com

Bug Tracker
-----------
Bugs are tracked on GitHub Issues. In case of trouble, please check there if your issue has already been reported.

Maintainer
==========
.. image:: https://cybrosys.com/images/logo.png
   :target: https://cybrosys.com

This module is maintained by Cybrosys Technologies.
For support and more information, please visit https://www.cybrosys.com

Further information
===================
HTML Description: `<static/description/index.html>`__
