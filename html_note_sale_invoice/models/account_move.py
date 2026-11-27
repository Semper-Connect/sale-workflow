from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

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

    @api.depends(
        "invoice_line_ids.sale_line_ids.order_id.project_ids",
        "invoice_line_ids.sale_line_ids.order_id.project_id",
        "source_task_id.project_id",
    )
    def _compute_source_project_ids(self):
        for move in self:
            sale_orders = move.invoice_line_ids.sale_line_ids.order_id
            projects = sale_orders.mapped("project_ids") | sale_orders.mapped(
                "project_id"
            )
            projects |= move.source_task_id.project_id
            move.source_project_ids = projects

    @api.depends_context("uid")
    def _compute_current_partner_id(self):
        for move in self:
            move.current_partner_id = self.env.user.partner_id

    @api.onchange("source_task_id")
    def _onchange_source_task_id(self):
        if self.source_task_id:
            self.rich_note_html = self.source_task_id.description or False
