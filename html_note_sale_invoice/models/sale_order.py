from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    source_task_id = fields.Many2one(
        "project.task",
        string="Task / To-do source",
        ondelete="set null",
        copy=True,
    )
    rich_note_html = fields.Html(string="Formatted note", sanitize=True, copy=True)
    source_project_ids = fields.Many2many(
        "project.project", compute="_compute_source_project_ids"
    )
    current_partner_id = fields.Many2one(
        "res.partner", compute="_compute_current_partner_id"
    )

    @api.depends("project_ids", "project_id", "source_task_id.project_id")
    def _compute_source_project_ids(self):
        for order in self:
            projects = order.project_ids | order.project_id
            projects |= order.source_task_id.project_id
            order.source_project_ids = projects

    @api.depends_context("uid")
    def _compute_current_partner_id(self):
        for order in self:
            order.current_partner_id = self.env.user.partner_id

    @api.onchange("source_task_id")
    def _onchange_source_task_id(self):
        if self.source_task_id:
            self.rich_note_html = self.source_task_id.description or False

    def _prepare_invoice(self):
        values = super()._prepare_invoice()
        values.update(
            source_task_id=self.source_task_id.id,
            rich_note_html=self.rich_note_html,
        )
        return values
