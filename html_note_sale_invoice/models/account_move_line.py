from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import html2plaintext


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    note_html = fields.Html(
        string="Formatted note",
        sanitize=True,
        copy=True,
        help="Richly formatted text used on this note line.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        for line in lines.filtered("note_html").filtered(
            lambda item: item.display_type == "line_note"
        ):
            plain_text = line._get_html_note_plain_name()
            if line.name != plain_text:
                super(AccountMoveLine, line).write({"name": plain_text})
        return lines

    def write(self, vals):
        result = super().write(vals)
        if "note_html" in vals:
            for line in self.filtered(lambda item: item.display_type == "line_note"):
                plain_text = line._get_html_note_plain_name()
                if line.name != plain_text:
                    super(AccountMoveLine, line).write({"name": plain_text})
        return result

    def _get_html_note_plain_name(self):
        self.ensure_one()
        return html2plaintext(self.note_html or "").strip()

    def action_open_html_note_wizard(self):
        move_ids = self.mapped("move_id").ids
        move_id = self.env.context.get("order_id")
        if not move_id:
            if len(move_ids) > 1:
                raise UserError(_("Select lines from only one invoice."))
            move_id = move_ids[0] if move_ids else False

        context = {"default_account_move_id": move_id}
        if move_id:
            move = self.env["account.move"].browse(move_id)
            sale_orders = move.invoice_line_ids.sale_line_ids.order_id
            projects = sale_orders.mapped("project_ids") | sale_orders.mapped(
                "project_id"
            )
            projects |= move.source_task_id.project_id
            context["default_project_ids"] = [(6, 0, projects.ids)]
            context["html_note_project_ids"] = projects.ids
            context["default_source_task_id"] = move.source_task_id.id
        if move_id:
            existing_note = self.env["account.move.line"].search(
                [
                    ("move_id", "=", move_id),
                    ("display_type", "=", "line_note"),
                    ("note_html", "!=", False),
                ],
                limit=1,
            )
            if existing_note:
                context.update(
                    default_account_move_line_id=existing_note.id,
                    default_note_html=existing_note.note_html,
                )
        return (
            self.env["html.note.sale.invoice.wizard"]
            .with_context(**context)
            .action_open()
        )
