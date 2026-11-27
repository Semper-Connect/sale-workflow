from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import html2plaintext


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    note_html = fields.Html(
        string="Formatted note",
        sanitize=True,
        copy=True,
        help="Richly formatted text used on this note line and its invoice line.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        for line in lines.filtered("note_html").filtered(
            lambda item: item.display_type == "line_note"
        ):
            plain_text = line._get_html_note_plain_name()
            if line.name != plain_text:
                super(SaleOrderLine, line).write({"name": plain_text})
        return lines

    def write(self, vals):
        result = super().write(vals)
        if "note_html" in vals:
            for line in self.filtered(lambda item: item.display_type == "line_note"):
                plain_text = line._get_html_note_plain_name()
                if line.name != plain_text:
                    super(SaleOrderLine, line).write({"name": plain_text})
        return result

    def _get_html_note_plain_name(self):
        self.ensure_one()
        return html2plaintext(self.note_html or "").strip()

    def action_open_html_note_wizard(self):
        order_ids = self.mapped("order_id").ids
        order_id = self.env.context.get("order_id")
        if not order_id:
            if len(order_ids) > 1:
                raise UserError(_("Select notes from only one quotation or order."))
            order_id = order_ids[0] if order_ids else False

        context = {"default_sale_order_id": order_id}
        if order_id:
            order = self.env["sale.order"].browse(order_id)
            projects = order.project_ids | order.project_id
            context["default_project_ids"] = [(6, 0, projects.ids)]
            context["html_note_project_ids"] = projects.ids
            context["default_source_task_id"] = order.source_task_id.id
        if order_id:
            existing_note = self.env["sale.order.line"].search(
                [
                    ("order_id", "=", order_id),
                    ("display_type", "=", "line_note"),
                    ("note_html", "!=", False),
                ],
                limit=1,
            )
            if existing_note:
                context.update(
                    default_sale_order_line_id=existing_note.id,
                    default_note_html=existing_note.note_html,
                )
        return (
            self.env["html.note.sale.invoice.wizard"]
            .with_context(**context)
            .action_open()
        )

    def _prepare_invoice_line(self, **optional_values):
        values = super()._prepare_invoice_line(**optional_values)
        if self.display_type == "line_note" and self.note_html:
            values["note_html"] = self.note_html
        return values
