from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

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

    @api.depends("invoice_line_ids.display_type", "invoice_line_ids.note_html")
    def _compute_rich_note_preview(self):
        for move in self:
            formatted_note = move.invoice_line_ids.filtered(
                lambda line: line.display_type == "line_note" and line.note_html
            )[:1]
            move.rich_note_preview = formatted_note.note_html or False
