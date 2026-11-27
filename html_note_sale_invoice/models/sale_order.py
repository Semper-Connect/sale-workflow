from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    source_task_id = fields.Many2one(
        "project.task",
        string="Task / To-do source",
        ondelete="set null",
        copy=True,
    )
    rich_note_preview = fields.Html(
        string="Formatted note preview",
        compute="_compute_rich_note_preview",
        sanitize=True,
    )

    @api.depends("order_line.display_type", "order_line.note_html")
    def _compute_rich_note_preview(self):
        for order in self:
            formatted_note = order.order_line.filtered(
                lambda line: line.display_type == "line_note" and line.note_html
            )[:1]
            order.rich_note_preview = formatted_note.note_html or False

    def _prepare_invoice(self):
        values = super()._prepare_invoice()
        values["source_task_id"] = self.source_task_id.id
        return values
