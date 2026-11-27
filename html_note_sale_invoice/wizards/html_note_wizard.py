from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import html2plaintext, is_html_empty


class HtmlNoteWizard(models.TransientModel):
    _name = "html.note.sale.invoice.wizard"
    _description = "Add or edit a formatted note"

    sale_order_id = fields.Many2one("sale.order", readonly=True)
    account_move_id = fields.Many2one("account.move", readonly=True)
    sale_order_line_id = fields.Many2one(
        "sale.order.line",
        string="Existing note to edit (optional)",
        domain="[('order_id', '=', sale_order_id), ('display_type', '=', 'line_note')]",
    )
    account_move_line_id = fields.Many2one(
        "account.move.line",
        string="Existing note to edit (optional)",
        domain=(
            "[('move_id', '=', account_move_id), " "('display_type', '=', 'line_note')]"
        ),
    )
    note_html = fields.Html(string="Note", sanitize=True)

    @api.model
    def action_open(self):
        context = dict(self.env.context)
        context.setdefault("dialog_size", "large")
        return {
            "type": "ir.actions.act_window",
            "name": _("Formatted note"),
            "res_model": self._name,
            "view_mode": "form",
            "views": [
                (
                    self.env.ref("html_note_sale_invoice.html_note_wizard_form").id,
                    "form",
                )
            ],
            "target": "new",
            "context": context,
        }

    @api.onchange("sale_order_line_id")
    def _onchange_sale_order_line_id(self):
        if self.sale_order_line_id:
            self.note_html = self.sale_order_line_id.note_html

    @api.onchange("account_move_line_id")
    def _onchange_account_move_line_id(self):
        if self.account_move_line_id:
            self.note_html = self.account_move_line_id.note_html

    def action_apply(self):
        self.ensure_one()
        if is_html_empty(self.note_html):
            raise UserError(_("Enter some content for the note."))
        if bool(self.sale_order_id) == bool(self.account_move_id):
            raise UserError(_("Choose either a quotation/order or an invoice."))

        values = {
            "display_type": "line_note",
            "note_html": self.note_html,
            "name": html2plaintext(self.note_html or "").strip() or " ",
        }
        if self.sale_order_id:
            if self.sale_order_line_id:
                if (
                    self.sale_order_line_id.order_id != self.sale_order_id
                    or self.sale_order_line_id.display_type != "line_note"
                ):
                    raise UserError(
                        _("The selected note does not belong to this order.")
                    )
                existing_note = self.env["sale.order.line"].search(
                    [
                        ("order_id", "=", self.sale_order_id.id),
                        ("display_type", "=", "line_note"),
                        ("note_html", "!=", False),
                    ],
                    limit=1,
                )
                if existing_note and existing_note != self.sale_order_line_id:
                    raise UserError(
                        _("Only one formatted note is allowed on an order.")
                    )
                self.sale_order_line_id.write({"note_html": self.note_html})
            else:
                existing_note = self.env["sale.order.line"].search(
                    [
                        ("order_id", "=", self.sale_order_id.id),
                        ("display_type", "=", "line_note"),
                        ("note_html", "!=", False),
                    ],
                    limit=1,
                )
                if existing_note:
                    existing_note.write({"note_html": self.note_html})
                else:
                    self.env["sale.order.line"].create(
                        {"order_id": self.sale_order_id.id, **values}
                    )
        else:
            if self.account_move_line_id:
                if (
                    self.account_move_line_id.move_id != self.account_move_id
                    or self.account_move_line_id.display_type != "line_note"
                ):
                    raise UserError(
                        _("The selected note does not belong to this invoice.")
                    )
                existing_note = self.env["account.move.line"].search(
                    [
                        ("move_id", "=", self.account_move_id.id),
                        ("display_type", "=", "line_note"),
                        ("note_html", "!=", False),
                    ],
                    limit=1,
                )
                if existing_note and existing_note != self.account_move_line_id:
                    raise UserError(
                        _("Only one formatted note is allowed on an invoice.")
                    )
                self.account_move_line_id.write({"note_html": self.note_html})
            else:
                existing_note = self.env["account.move.line"].search(
                    [
                        ("move_id", "=", self.account_move_id.id),
                        ("display_type", "=", "line_note"),
                        ("note_html", "!=", False),
                    ],
                    limit=1,
                )
                if existing_note:
                    existing_note.write({"note_html": self.note_html})
                else:
                    self.env["account.move.line"].create(
                        {"move_id": self.account_move_id.id, **values}
                    )
        return {"type": "ir.actions.act_window_close"}
