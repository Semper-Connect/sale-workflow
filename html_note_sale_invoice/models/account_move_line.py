from odoo import api, fields, models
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
        context = {}
        if self:
            self.ensure_one()
            context.update(
                default_account_move_id=self.move_id.id,
                default_account_move_line_id=self.id,
                default_note_html=self.note_html,
            )
        else:
            context["default_account_move_id"] = self.env.context.get("order_id")
        return (
            self.env["html.note.sale.invoice.wizard"]
            .with_context(**context)
            .action_open()
        )
