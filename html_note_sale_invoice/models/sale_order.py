from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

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
