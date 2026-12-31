# -*- coding: utf-8 -*-
from email.policy import default
from odoo import models, fields, api, _
from odoo.api import ondelete
from odoo.exceptions import ValidationError
from markupsafe import Markup

Opportunity_Selection = [("lease", "Lease"), ("sale", "Sale"), ("custom", "Custom"), ("lto", "LTO")]


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    opportunity = fields.Selection(selection=Opportunity_Selection, string='Type')
    custom_project_no = fields.Char('CP#',help="Custom Project Number")
    project_id = fields.Many2one('project.project', string='Linked Project', ondelete='cascade')
    current_company = fields.Many2one('res.company', compute = "_compute_current_company")
    current_company_id = fields.Many2one('res.company')

    @api.onchange('stage_id')
    def _onchange_stage_id(self):
        """ For generating CP no. and custom project based on that """
        qualified = self.env.ref('crm.stage_lead2')
        if self.name and self.stage_id == qualified and self.opportunity == 'custom' and not self.custom_project_no and self.current_company_id.id in [6, 7, 8, 9, 10, 11]:
            self.custom_project_no = self.env['ir.sequence'].next_by_code(
                'crm.lead.cp') or _('')
            existing_project = self.env['project.project'].search([('name', '=', self.custom_project_no)])
            if self.custom_project_no and not existing_project:
                static_stages = [
                    self.env.ref('custom_projects.crm_project_stage_1').id,
                    self.env.ref('custom_projects.crm_project_stage_2').id,
                    self.env.ref('custom_projects.crm_project_stage_3').id,
                    self.env.ref('custom_projects.crm_project_stage_4').id,
                    self.env.ref('custom_projects.crm_project_stage_5').id
                ]

                # Get dynamic stages from task types marked for custom projects
                custom_stages = self.env['project.task.type'].search([
                    ('for_custom_projects', '=', True),
                    ('id', 'not in', static_stages)
                ]).ids

                # Combine static and custom stages
                all_stage_ids = list(set(static_stages + custom_stages))

                project = self.env['project.project'].create({
                    'name': self.custom_project_no,
                    'crm_lead_id': self._origin.id,
                    'company_id': self.company_id.id if self.company_id else False,
                    'type_ids': [(4, stage_id) for stage_id in all_stage_ids]
                })

                self.create_tasks(project)
                self.project_id = project
                body = Markup(f"<strong>Project</strong> created"
                              "<ul>"
                              f"<li><strong>{project._get_html_link()}</strong></li>"
                              "</ul>")
                self._origin.message_post(body=body, )

    def create_tasks(self, project):
        """ Creating tasks inside the Custom Project """
    # In stage 1 - Pre-PO/Proposal
        self.env['project.task'].create({
            'name': 'Project Qualification',
            'sequence': 0,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                    <div data-oe-version="1.2">
                        <p><strong>Director of Sales</strong></p>
                        <ul style="list-style-type: none; padding-left: 0;">
                            <li style="text-indent: 2em;">&#9633; Customer Funding</li>
                            <li style="text-indent: 2em;">&#9633; RG Capabilities</li>
                            <li style="text-indent: 2em;">&#9633; Geographic Location</li>
                            <li style="text-indent: 2em;">&#9633; Competition</li>
                            <li style="text-indent: 2em;">&#9633; Building Specifications</li>
                            <li style="text-indent: 2em;">&#9633; Provide $/SF pricing to customer</li>
                        </ul>
                    </div>
                """,
        })
        self.env['project.task'].create({
            'name': 'Project Planning',
            'sequence': 1,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                           <div data-oe-version="1.2" data-last-history-steps="1717952285888130">
                                <strong>Director of Sales</strong>
                            </div>
                            <ul class="o_checklist">
                                <li>Gather Building Requirements</li>
                                <li>Obtain Floor Plans</li>
                                <li>Utilize Project Planning Guide</li>
                            </ul>
                            <div>If vendor pre-qualification is required:</div>
                            <div>
                                <strong>Sales Support Specialist</strong>
                            </div>
                            <ul class="o_checklist">
                                <li>Completes &amp; Submits documents, New Customer Setup form</li>
                            </ul>
                            <div>
                                <br>
                            </div>
                       """,
        })
        self.env['project.task'].create({
            'name': 'Project Risk Evaluation',
            'sequence': 2,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                    <div data-oe-version="1.2" data-last-history-steps="2190524654353224">
                        <strong>Technical Design Engineer</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>Risk Evaluation - refer to P-052</li>
                        <li>Custom Project Risk Evaluation Spreadsheet (F-142)</li>
                        <li>Define due date for review</li>
                        <li>Mitigation strategies captured &amp; risk category determined</li>
                        <li>Risk reviewed and project approved or denied via signature</li>
                    </ul>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>         
                   """,
        })
        self.env['project.task'].create({
            'name': 'Project Approval or Denial',
            'sequence': 3,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                    <div data-oe-version="1.2" data-last-history-steps="1296880542884677">If Project Approved:</div>
                    <div>
                        <strong>Custom Project Sales Manager</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>Is bid budgetary or firm?</li>
                        <li>Assign
                            <strong>Estimator</strong>
                        </li>
                        <li>Move status to "Bid" in CRM</li>
                        <li>Assigns CP #</li>
                    </ul>
                    <div>If Project Denied:</div>
                    <div>
                        <strong>Custom Project Sales Manager</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>Informs <strong>Director of Sales</strong> or Customer indicating no-bid
                        </li>
                    </ul>
                    <div>
                        <strong>Director of Sales&nbsp;</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>Moves status to vetted and closes CRM opportunity</li>
                    </ul>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>         
                   """,
        })
        self.env['project.task'].create({
            'name': 'Estimator Review',
            'sequence': 4,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                    <div data-oe-version="1.2" data-last-history-steps="934351471055056">
                        <strong>Estimator</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>Review Risk Evaluation</li>
                        <li>Review Floor Plan</li>
                        <li>Review Site Plan (RFI if missing)</li>
                        <li>Review Project Planning Guide</li>
                        <li>Review Customer Scope of Work (confirm with <strong>Director of Sales</strong> if missing)
                        </li>
                        <li>Review all other provided documentation</li>
                        <li>Identifies bid RFIs</li>
                        <li>Identifies exceptions &amp; deviations</li>
                        <li>Include risk mitigation suggestion in estimate</li>
                    </ul>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                   """,
        })
        self.env['project.task'].create({
            'name': 'Technical Design Engineer Review',
            'sequence': 5,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                            <div data-oe-version="1.2" data-last-history-steps="1464430221598843">
                                <strong>Technical Design Engineer</strong>
                            </div>
                            <ul class="o_checklist">
                                <li>Reviews all project documents</li>
                                <li>Identifies bid RFIs</li>
                                <li>Identifies Exceptions and Deviations</li>
                                <li>Identifies specific scope items with redlines</li>
                                <li>Reviews the project for "why"</li>
                                <li>Identifies gaps in RG capabilities, timelines, subcontractors, etc.</li>
                                <li>Facilitates customer conversation regarding scope with <strong>Estimator</strong> &amp;
                                    <strong>Director of Sales</strong>
                                </li>
                            </ul>
                            <div>
                                <br>
                            </div>
                            <div>
                                <br>
                            </div>
                            <div>
                                <br>
                            </div>
                            <div>
                                <br>
                            </div>
                           """,
        })
        self.env['project.task'].create({
            'name': 'Bid RFIs',
            'sequence': 6,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                    <div data-oe-version="1.2" data-last-history-steps="2170427948915971">
                        <strong>Estimator</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>Send bid RFIs to customer, including
                            <strong>Director of Sales</strong>
                        </li>
                    </ul>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                  """,
        })
        self.env['project.task'].create({
            'name': 'Estimator Review',
            'sequence': 7,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                    <div data-oe-version="1.2" data-last-history-steps="1771326306247137">
                        <strong>Estimator</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>Does Architect need to be consulted for scope/code implications</li>
                        <li>Facilitate call with RG <strong>Mechanical Engineer</strong> &amp; HVAC unit/controls vendor
                        </li>
                        <li>Work with <strong>Electrical Engineer</strong> to provide estimate of equipment sizing
                        </li>
                        <li>Solicit <strong>Quality Compliance Coordinator</strong> review of customer quality
                            documents/scope and code compliance
                        </li>
                        <li>Utilize Estimating Log &amp; PM Handoff Checklist</li>
                        <li>Include
                            <strong>Technical Design Engineer</strong>
                        </li>
                    </ul>
                    <div>
                        <strong>Structural Engineer</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>To provide estimate of member sizing</li>
                    </ul>
                    <div>
                        <strong>Mechanical Engineer</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>To provide HVAC unit size estimate &amp; plumbing</li>
                    </ul>
                    <div>
                        <strong>Electrical Engineer</strong>
                    </div>
                    <ul class="o_checklist">
                        <li>Work with <strong>Estimator</strong> to provide estimate of equipment sizing
                        </li>
                    </ul>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                    <div>
                        <br>
                    </div>
                          """,
        })
        self.env['project.task'].create({
            'name': 'Floor Plan',
            'sequence': 8,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                           <div data-oe-version="1.2" data-last-history-steps="2725531191527985">
                                <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Request Drafting team to create floor plan (if not already created)</li><li>Share relevant project information with <strong>Drafting</strong></li></ul><div><strong>Drafting</strong></div><ul class="o_checklist"><li>If MEP conceptual design is not complete,&nbsp;can start on architectural portion of floor plan</li></ul><p><br></p>
                            </div>
                           """,
        })
        self.env['project.task'].create({
            'name': 'T&C Review',
            'sequence': 9,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                              <div data-oe-version="1.2" data-last-history-steps="1977258807223596">
                                 <div><strong>Director of Sales</strong></div><ul class="o_checklist"><li>Reviewed customer information for MSA</li></ul><div>If MSA exist:</div><ul class="o_checklist"><li>Check dates and verify with <strong>Risk Manager</strong></li></ul><div>If MSA <u>does not</u> exist</div><ul class="o_checklist"><li>Send customer T&amp;C's to contracts</li><li>Final T&amp;Cs not required to be completed prior to submitting proposal</li></ul><div><strong>Estimator</strong></div><ul class="o_checklist"><li>Closing loop &amp; finalizing with DOS</li></ul><div><br></div><p><br></p>
                              </div>
                           """,
        })
        self.env['project.task'].create({
            'name': 'Conceptual Design & Vendor Quotes',
            'sequence': 10,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                            <div data-oe-version="1.2" data-last-history-steps="4248919307178519">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Scope items that need quotes from vendors is determined</li><li>Sends RFQs</li><li>Communicate/utilize conceptual design</li><li>Obtain structural frame quote from SFC or JR</li><li>Determine scope of each vendor and evaluate for gaps</li><li>Keep <strong>Technical Design Engineer</strong> informed</li><li class="oe-nested"></ul><div><br></div><p><br></p>
                    </div>
                       """,
        })
        self.env['project.task'].create({
            'name': 'Design Fees',
            'sequence': 11,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                   <div data-oe-version="1.2" data-last-history-steps="2690678332829440">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Send request to internal <strong>Structural/Mechanical/Plumbing Engineers</strong> to obtain design fees</li><li class="oe-nested"><ul class="o_checklist"><li>Provide relevant information from project documents: 2D vs 3D design, as-built drawings, number of submittals, etc. </li><li>Provide technical information from project documents: what is design scope?</li><li>Design Fee spreadsheets can be used if small, standard project.&nbsp;&nbsp;</li></ul></li></ul><ul><li class="oe-nested"><ul><li class="oe-nested"><ul><li class="oe-nested"><ul><li>If there are Customer technical specifications or if the project has ANY non-standard elements, the fee spreadsheets shall not be used.</li></ul></li></ul></li></ul></li></ul><ul class="o_checklist"><li class="oe-nested"><ul class="o_checklist"><li>Include <strong>Technical Design Engineer</strong> on communications with architect and engineers</li></ul></li><li class="oe-nested"><br></li><li class="oe-nested"><ul class="o_checklist"><li class="oe-nested"><ul class="o_checklist"><li class="oe-nested"><ul class="o_checklist"><li>Solicit assistance from <strong>Technical Design Engineer</strong> if needed.</li></ul></li></ul></li></ul></li></ul><div><br></div><ul class="o_checklist"><li class="oe-nested"><br></li></ul><div><br></div><p><br></p>
                    </div>
                               """,
        })
        self.env['project.task'].create({
            'name': 'Quality Review',
            'sequence': 12,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                             <div data-oe-version="1.2" data-last-history-steps="3640137476695364">
                                <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Send request <strong>Quality Compliance Coordinator</strong> to review</li><li>Include <strong>Technical Design Engineer </strong>on communication</li></ul><div><strong>Quality Compliance Coordinator</strong></div><ul class="o_checklist"><li>Review state drawing review and inspection requirements</li><li>Determine specific testing &amp; inspection requirements</li></ul><ul><li>Solicit assistance from<strong> Technical Design Engineer</strong>, as needed</li></ul><div><br></div><div><br></div><ul class="o_checklist"><li class="oe-nested"><br></li></ul><div><br></div><p><br></p>
                            </div>
                                       """,
        })
        self.env['project.task'].create({
            'name': 'Transportation Quote',
            'sequence': 13,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                   <div data-oe-version="1.2" data-last-history-steps="3012117087742821">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Send&nbsp;request to <strong>Transportation</strong> for quote</li><li class="oe-nested">Include:</li></ul><ul><li class="oe-nested"><ul><li class="oe-nested"><ul><li>Number of building sections</li><li>estimated shipping dimensions (use conceptual design)</li><li>estimated weights of each section</li><li>estimate of field BOM</li></ul></li></ul></li></ul><div><br></div><div><br></div><div><br></div><ul class="o_checklist"><li class="oe-nested"><br></li></ul><div><br></div><p><br></p>
                    </div>
                                              """,
        })
        self.env['project.task'].create({
            'name': 'On-Site Quote',
            'sequence': 14,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                          <div data-oe-version="1.2" data-last-history-steps="4025274584854550">
                            <div><strong>Estimator</strong></div><ul class="o_checklist"><li>RFQ sent to <strong>On-Site</strong> including all relevant project information</li></ul><div><span style="width: 40px;" class="oe-tabs">	</span>​<span style="width: 40px;" class="oe-tabs">	</span>​Include:</div><ul><li class="oe-nested"><ul><li class="oe-nested"><ul><li>All project documents</li><li>Sub-contractor scope</li><li>Conceptual design</li><li>Outlined and expected scope for On-Site team</li></ul></li></ul></li></ul><ul class="o_checklist"><li>Include <strong>Technical Design Engineer</strong> on communication</li></ul><div><br></div><div><br></div><div><br></div><ul class="o_checklist"><li class="oe-nested"><br></li></ul><div><br></div><p><br></p>
                          </div>
                          """,
        })
        self.env['project.task'].create({
            'name': 'Technical Review of Quotes',
            'sequence': 15,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                <div data-oe-version="1.2" data-last-history-steps="3688111396305117">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Review of vendor and/or subcontractor quotes for scope accuracy</li><li>Ensure RG does not have gaps in proposal scope with customer</li><li>Review subcontractor pricing.&nbsp; Request additional bids, if necessary.</li></ul><div><strong>Technical Design Engineer</strong></div><ul class="o_checklist"><li>Review of vendor and/or subcontractor quotes for scope accuracy</li><li>Ensure RG does not have gaps in proposal scope with customer</li><li>Review subcontractor pricing.&nbsp;</li></ul><div><br></div>
                    </div>
                                 """,
        })
        self.env['project.task'].create({
            'name': 'Details',
            'sequence': 16,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                      <div data-oe-version="1.2" data-last-history-steps="1534633467780902">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Set Due dates for quotes</li><li>Coordinates with all parties working on quote</li><li>Share Bid RFI responses with team</li><li>Review estimator Log/PM Handoff Checklist for outstanding items</li></ul><div><br></div>
                    </div>
                                         """,
        })
        self.env['project.task'].create({
            'name': 'Floor Plan',
            'sequence': 17,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                       <div data-oe-version="1.2" data-last-history-steps="3558850492080247">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Review redlines from <strong>Drafting</strong></li><li>Shares floor plan with <strong>Technical Design Engineer</strong></li><li>Sends redlined floor plan back to <strong>Drafting</strong><br></li></ul><div><strong>Technical Design Engineer</strong></div><ul class="o_checklist"><li>Reviews and redlines as necessary</li><li>Cross check to make sure floor plan matches customer expectation</li><li>Coordinate proposal and scope offering</li><li class="oe-nested"></ul><div><br></div><div><br></div>
                    </div>
                                                """,
        })
        self.env['project.task'].create({
            'name': 'Building Estimate',
            'sequence': 18,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                            <div data-oe-version="1.2" data-last-history-steps="1521822574702601">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Complete material and labor take-offs</li><li>Input vendor and sub-contractor quotes into ProEst</li><li>Coordinate ProEst entries with Proposal and Floor Plan</li><li>Include risk mitigation items in estimate</li></ul><ul><li>If subcontractor numbers include work across multiple work ticket steps, the number needs to be separated per step</li></ul><div><br></div><div><br></div>
                    </div>
                                                        """,
        })
        self.env['project.task'].create({
            'name': 'Proposal',
            'sequence': 19,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                                <div data-oe-version="1.2" data-last-history-steps="2073740224339151">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Use appropriate standard template for building type</li><li>Communicate proposal and floor plan to Post-PO team</li></ul><div>Edit standard template for:&nbsp;</div><ul><li>ProEst</li><li>Floor Plan</li><li>Customer scope</li><li>Project Planning Guide</li><li>Risk mitigation items</li><li>Items that are edited per project (highlighted yellow)</li><li class="oe-nested"></ul><div><br></div>
                    </div>
                                                               """,
        })
        self.env['project.task'].create({
            'name': 'Schedule',
            'sequence': 20,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                     <div data-oe-version="1.2" data-last-history-steps="1948512401093789">
                        <div><strong>Technical Design Engineer</strong></div><ul class="o_checklist"><li>Create Gantt Chart schedule in Microsoft Project if required as part of bid submittal</li><li>Send schedule to Supply Chain Manager, copy <strong>Director of Manufacturing</strong> for review prior to sending to <strong>Estimator</strong></li></ul><div><strong>Supply Chain Manager</strong></div><ul class="o_checklist"><li>Evaluates schedule with shop capacity</li><li class="oe-nested"></ul><div><br></div>
                    </div>
                                                                       """,
        })
        self.env['project.task'].create({
            'name': 'Final',
            'sequence': 21,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                             <div data-oe-version="1.2" data-last-history-steps="1140453513517181">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Finish ProEst, Proposal, Clarifications/Exceptions Spreadsheet</li><li class="oe-nested"><ul><li class="oe-nested"><ul><li>Include assumptions or basis of design to be indicated in proposal</li><li>Specific items from project documents to be indicated in proposal and captured in ProEst</li></ul></li></ul></li><li>Reviews floor plan, ProEst and Proposal for coordination</li><li>Finalize Estimating Log/PM Handoff Checklist</li></ul><div><br></div><ul class="o_checklist"><li class="oe-nested"><br></li></ul><div><br></div>
                    </div>
                                                                               """,
        })
        self.env['project.task'].create({
            'name': 'Bid Review Meeting',
            'sequence': 22,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                            <div data-oe-version="1.2" data-last-history-steps="162552866822529">
                        <div><strong>Technical Design Engineer</strong></div><ul class="o_checklist"><li>Schedule meeting at least one day prior to bid due date for technical and commercial items</li><li>Include:&nbsp; <strong>Custom Sales Project Manager</strong> and <strong>Estimator</strong>, <strong>Director of Sales</strong> (Optional)</li></ul><div>Review the following:</div><ul class="o_checklist"><li>Review of project Documents</li><li>ProEst items assigned to the correct step</li><li>Floor Plan</li><li>Clarifications &amp; Exceptions Spreadsheet</li><li>Risk evaluation mitigation</li><li>Do floorplan, proposal &amp; ProEst all coordinate?</li><li>Other documentation required with the quote</li><li class="oe-nested"><ul><li class="oe-nested"><ul><li>If there are outstanding quotes, the above shall still occur and the outstanding items discussed</li></ul></li></ul></li><li>Review Estimating Log &amp; PM Handoff Checklist</li></ul><div><strong>Estimator</strong></div><ul class="o_checklist"><li>Update documents based on discussions</li></ul><div><br></div><div><br></div>
                    </div>
                        """,
        })
        self.env['project.task'].create({
            'name': 'Final Submittal',
            'sequence': 23,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                            <div data-oe-version="1.2" data-last-history-steps="4135261400762316">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Incorporates feedback from Bid Review Meeting</li><li>Sends final bid documents to <strong>Director of Sales</strong> or <strong>Sales Support</strong> (if portal submission)</li><li class="oe-nested"><ul><li class="oe-nested"><ul><li>Proposal</li><li>Exceptions &amp; Deviations Spreadsheet</li><li>Floor Plan</li></ul></li></ul></li><li>Update project status in CRM</li><li class="oe-nested"><ul><li class="oe-nested"><ul><li>% Closure</li><li>Proposal Sent Date</li><li>Proposal Expiration Date</li><li>Proposal Amount</li></ul></li></ul></li><li>Confirms CRM data on project for accuracy</li><li class="oe-nested"><ul class="o_checklist"><li class="oe-nested"></ul></li></ul><div><br></div>
                    </div>
                               """,
        })
        self.env['project.task'].create({
            'name': 'Submittal Follow-Up',
            'sequence': 24,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                            <div data-oe-version="1.2" data-last-history-steps="2406043870978716">
                        <div><strong>Director of Sales</strong></div><ul class="o_checklist"><li>Communicate with Customer on proposal Status</li><li>Obtain tax exemption certificate, if applicable</li></ul><div><strong>Custom Projects Sales Manager</strong></div><ul class="o_checklist"><li>Communicates with <strong>Director of Sales</strong> for updates</li></ul><div><strong>Custom Projects Sales Manager</strong><b>&nbsp;</b>or&nbsp;<strong>Estimator</strong></div><ul class="o_checklist"><li>Update closure percentage in CRM on weekly reporting</li></ul><div><br></div>
                    </div>
                                      """,
        })
        self.env['project.task'].create({
            'name': 'Submittal Revisions',
            'sequence': 25,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                              <div data-oe-version="1.2" data-last-history-steps="2859254315430372">
                        <div><strong>Estimator</strong></div><ul class="o_checklist"><li>Fields questions from <strong>Director of Sales </strong>&amp; Customer</li><li>Keep <strong>Technical Design Engineer </strong>informed</li><li>Solicit assistance from Subject Matter Experts, as needed</li></ul><div>For scope changes:</div><div><strong>Director of Sales</strong></div><ul class="o_checklist"><li>Submits Revision Request</li><li class="oe-nested"><ul><li class="oe-nested"><ul><li>Use CP Revision Request Form F-113</li></ul></li></ul></li></ul><div><strong>Estimator</strong></div><ul class="o_checklist"><li>Updates proposal, Bid RFI, Exceptions &amp; Deviations spreadsheet &amp; Floor Plan</li><li>Resubmits to Customer</li><li>Update revision number to track changes</li></ul><div><br></div>
                    </div>
                           """,
        })
        self.env['project.task'].create({
            'name': 'PO Receipt',
            'sequence': 26,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                <div data-oe-version="1.2" data-last-history-steps="1631924734724201">
                        <div><strong>Director of Sales</strong></div><ul class="o_checklist"><li>Reviews document for inclusion of items listed on Purchase Order Checklist (Form-143)</li><li>Complete&nbsp;Purchase Order Checklist (Form-143)</li><li>Communicate with Customer on missing items for incorporation into revised Purchase Order</li><li>Obtain Tax Exemption Certificate from Customer, if applicable</li><li>Send Purchase Order and Purchase Order Checklist (F-143) to team once checklist items are satisfied.</li></ul><div><strong>Project Engineering Manager&nbsp;</strong></div><ul class="o_checklist"><li><font style="background-color: rgba(247, 198, 206, 0.6);">AUTOMATED:</font> Assigns <strong>Project Manager</strong> within 24 hours of PO receipt</li></ul><div><strong>Project Manager</strong></div><ul class="o_checklist"><li><font style="background-color: rgba(247, 198, 206, 0.6);">Captured in Christians Workflow: </font>Within 48 hours of PO receipt, establishes communication with the customer</li><li><font style="background-color: rgba(247, 198, 206, 0.6);">Captured in Christians Workflow:</font> Schedules meeting with <strong>Estimator</strong> for handoff</li></ul><div><br></div><div><br></div><div><font style="background-color: rgba(255, 239, 198, 0.6);">If there is an item on the checklist that is not included and Customer will not revise the PO, discuss with <strong>Custom Project Sales Manager</strong></font></div><div><font class="bg-o-color-4"><strong>Custom Project Sales Manager</strong>&nbsp;</font><br></div><ul class="o_checklist"><li>Reach out to internal personnel to discuss outstanding items</li><li>If agreement is reached, note on form</li></ul><div><strong>Director of Sales</strong></div><ul class="o_checklist"><li><span style="width: 28px;" class="oe-tabs">	</span>​If agreement is not reached, go back to Customer to obtain revised PO</li></ul><div><br></div><div><br></div>
                    </div>
                                 """,
        })
        self.env['project.task'].create({
            'name': 'Project Budget QC',
            'sequence': 27,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                               <div data-oe-version="1.2" data-last-history-steps="1447463185882476">
                        <div><strong>Technical Design Engineer</strong></div><ul class="o_checklist"><li>Verify items in estimate are correct on WT Step by reviewing ProEst</li><li>If changes needed, notify <strong>Estimator</strong> to make changes in ProEst</li></ul><div><br></div>
                    </div>
                 """,
        })
        self.env['project.task'].create({
            'name': 'Project Budget Creation',
            'sequence': 28,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                               <div data-oe-version="1.2" data-last-history-steps="3079610903982042">
                        <div><strong>Project Manager</strong></div><ul class="o_checklist"><li>Inform <strong>Planning &amp; Scheduling</strong> of correct ProEst Rev</li></ul><div><strong>Planning &amp; Scheduling</strong></div><ul class="o_checklist"><li>Inputs budget from ProEst into Odoo</li></ul><div><br></div>
                    </div>
                        """,
        })
        self.env['project.task'].create({
            'name': 'Estimator to Project Manager Handoff',
            'sequence': 29,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_1').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                            <div data-oe-version="1.2" data-last-history-steps="3613506992670268">
                        <div><strong>Project Manager&nbsp;</strong></div><ul class="o_checklist"><li><font style="background-color: rgba(247, 198, 206, 0.6);">Captured in Christians Workflow??</font> Schedule project handoff with <strong>Estimator</strong> before external kick-off meeting</li><li class="oe-nested"><ul class="o_checklist"><li>Include <strong>Custom Projects Sales Manager </strong>&amp; <strong>Technical Design Engineer</strong></li></ul></li><li>Review Estimator/PM Handoff Checklist with <strong>Estimator</strong></li></ul><div><br></div><div><br></div>
                    </div>
                """,
        })

    # In stage 2 - Project Startup
        self.env['project.task'].create({
            'name': 'Review PO documentation and RedGuard budget',
            'sequence': 0,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_2').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                       <div data-oe-version="1.2" data-last-history-steps="3746612119343595">
                        <div><strong><strong>Project Manager</strong></strong><br></div>
                    </div>
                    """,
        })
        # Task with an activity - Call
        self.env['project.task'].create({
            'name': 'External kickoff meeting',
            'sequence': 1,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_2').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                               <div data-oe-version="1.2" data-last-history-steps="3746612119343595">
                                <div><strong><strong>Project Manager</strong></strong><br></div>
                            </div>
                            """,
            }).activity_schedule(
                'mail.mail_activity_data_call',
                summary='Call Activity',
            )
        self.env['project.task'].create({
            'name': 'Customer approval of floor plans',
            'sequence': 2,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_2').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                       <div data-oe-version="1.2" data-last-history-steps="3746612119343595">
                                        <div><strong><strong>Project Manager</strong></strong><br></div>
                                    </div>
                                    """,
        })
        self.env['project.task'].create({
            'name': 'Define drawing due dates',
            'sequence': 3,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_2').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
        })
        self.env['project.task'].create({
            'name': 'Schedule reocurring customer calls',
            'sequence': 4,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_2').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
        })

    # In stage 3 - Design
        self.env['project.task'].create({
            'name': 'Notify RedGuard design team to start structural/architectural drawings',
            'sequence': 0,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                       <div data-oe-version="1.2" data-last-history-steps="3746612119343595">
                        <div><strong><strong>Project Manager</strong></strong><br></div>
                    </div>
                    """,
        })
        self.env['project.task'].create({
            'name': 'Obtain quotes for MEP/fire alarm design',
            'sequence': 1,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                               <div data-oe-version="1.2" data-last-history-steps="3746612119343595">
                                <div><strong><strong>Project Manager</strong></strong><br></div>
                            </div>
                            """,
        })
        self.env['project.task'].create({
            'name': 'Issue PO to Omega and Eng Subs w/ due dates',
            'sequence': 2,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                       <div data-oe-version="1.2" data-last-history-steps="3746612119343595">
                                        <div><strong><strong>Project Manager</strong></strong><br></div>
                                    </div>
                                    """,
        })
        self.env['project.task'].create({
            'name': 'Project Submittal',
            'sequence': 3,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                           <div data-oe-version="1.2" data-last-history-steps="3010702735337462">
                        <div><strong>Director of Sales</strong></div><ul class="o_checklist"><li>Submits floor plan &amp; Project Planning Guide or Customer Scope to CRFQ@REDGUARD.COM</li><li>Change CRM status to "Vetting"</li><li>Determine Payment Terms</li><li>Determine&nbsp;Tax Exemption Status</li><li class="oe-nested"><ul class="o_checklist"><li class="o_checked">Obtain Exemption Certificate</li></ul></li><li>Submit Floor Plan creation request to <strong>Drafting</strong></li></ul><div><br></div>
                    </div>
                """,
        })
        self.env['project.task'].create({
            'name': 'Creation of MEP, Fire Alarm & RedGuard Arch/Struct drawings',
            'sequence': 4,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                            <div data-oe-version="1.2" data-last-history-steps="3746612119343595">
                        <div><strong><strong>Engineering & Drafting</strong></strong><br></div>
                    </div>
                    """,
        })
        self.env['project.task'].create({
            'name': 'Review IFR Drawings',
            'sequence': 5,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                    <div data-oe-version="1.2" data-last-history-steps="2188351814860747">
                        <div><strong><strong><font style="background-color: rgba(247, 198, 206, 0.6);">Customer Responsibility</font></strong></strong><br></div>
                    </div>
                           """,
        })
        self.env['project.task'].create({
            'name': 'Customer drawing approval',
            'sequence': 6,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                           <div data-oe-version="1.2" data-last-history-steps="4243090849000394">
                        <div><strong>Project Manager</strong></div><ul class="o_checklist"><li>Distribute to <strong>Engineering</strong> &amp; <strong>Drafting</strong></li></ul><div><strong><strong></strong></strong><br></div>
                    </div>
                                   """,
        })
        self.env['project.task'].create({
            'name': 'Creation of sealed IFC drawings',
            'sequence': 7,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                             <div data-oe-version="1.2" data-last-history-steps="2993802278424710">
                        <div><strong><strong>Engineering </strong>&amp;<strong> Drafting</strong></strong><br></div>
                    </div>
                                           """,
        })
        self.env['project.task'].create({
            'name': 'Sent for State approval (if applicable)',
            'sequence': 8,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                    <div data-oe-version="1.2" data-last-history-steps="4462596867559046">
                        <div><strong><strong><strong><strong><strong>Quality</strong></strong></strong></strong></strong><br></div>
                    </div>
                    """,
        })
        self.env['project.task'].create({
            'name': 'Sent customer sealed IFC drawings & calculations',
            'sequence': 9,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_3').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                           <div data-oe-version="1.2" data-last-history-steps="3308375511249361">
                        <div><strong><strong><strong><strong><strong><strong>Project Manager</strong></strong></strong></strong></strong></strong><br></div>
                    </div>
                            """,
        })

    # In stage 4 - Manufacturing
        self.env['project.task'].create({
            'name': 'Obtain quotes for fabrication, subcontractor & equipment',
            'sequence': 0,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_4').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                       <div data-oe-version="1.2" data-last-history-steps="2533106028029997">
                        <div><strong><strong><strong><strong><strong><strong><strong>Project Manager</strong> &amp; <strong>Procurement</strong></strong></strong></strong></strong></strong></strong><br></div>
                    </div>
                        """,
        })
        self.env['project.task'].create({
            'name': 'Issue POs for fabrication, subcontractors & equipment',
            'sequence': 1,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_4').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                               <div data-oe-version="1.2" data-last-history-steps="2533106028029997">
                                <div><strong><strong><strong><strong><strong><strong><strong>Project Manager</strong> &amp; <strong>Procurement</strong></strong></strong></strong></strong></strong></strong><br></div>
                            </div>
                                """,
        })
        self.env['project.task'].create({
            'name': 'Pre-construction meeting',
            'sequence': 2,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_4').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                            <div data-oe-version="1.2" data-last-history-steps="574748209475835">
                        <div><strong><strong><strong><strong><strong><strong><strong><strong>Project Manager</strong></strong></strong></strong></strong></strong></strong></strong><br></div>
                    </div>
                """,
        })
        self.env['project.task'].create({
            'name': 'Schedule FAT',
            'sequence': 3,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_4').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                    <div data-oe-version="1.2" data-last-history-steps="574748209475835">
                                <div><strong><strong><strong><strong><strong><strong><strong><strong>Project Manager</strong></strong></strong></strong></strong></strong></strong></strong><br></div>
                            </div>
                        """,
        })
        self.env['project.task'].create({
            'name': 'Notify transportation of upcoming shipment',
            'sequence': 4,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_4').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                            <div data-oe-version="1.2" data-last-history-steps="574748209475835">
                                        <div><strong><strong><strong><strong><strong><strong><strong><strong>Project Manager</strong></strong></strong></strong></strong></strong></strong></strong><br></div>
                                    </div>
                                """,
        })

    # In stage 5 - Closeout
        self.env['project.task'].create({
            'name': 'Provide assistance to On-Site Team',
            'sequence': 0,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_5').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                           <div data-oe-version="1.2" data-last-history-steps="2533106028029997">
                            <div><strong><strong><strong><strong><strong><strong><strong>Project Manager</strong> &amp; <strong>Procurement</strong></strong></strong></strong></strong></strong></strong><br></div>
                        </div>
                            """,
        })
        self.env['project.task'].create({
            'name': 'Lessons learned meeting and project closeout',
            'sequence': 1,
            'stage_id': self.env.ref('custom_projects.crm_project_stage_5').id,
            'project_id': project.id,
            'user_ids': [(6, 0, [])],
            'description': """
                                   <div data-oe-version="1.2" data-last-history-steps="2533106028029997">
                                    <div><strong><strong><strong><strong><strong><strong><strong>Project Manager</strong> &amp; <strong>Procurement</strong></strong></strong></strong></strong></strong></strong><br></div>
                                </div>
                                    """,
        })

    @api.depends('opportunity')
    def _compute_current_company(self):
        """Assign current company"""
        self.current_company = self.env.company
        self.current_company_id = self.env.company
