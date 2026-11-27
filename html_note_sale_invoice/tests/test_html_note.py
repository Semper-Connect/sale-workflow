from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestHtmlSaleNote(TransactionCase):
    def test_html_note_is_sanitized_copied_and_rendered(self):
        partner = self.env["res.partner"].create({"name": "HTML note test"})
        order = self.env["sale.order"].create({"partner_id": partner.id})
        line = self.env["sale.order.line"].create(
            {
                "order_id": order.id,
                "display_type": "line_note",
                "name": "Plain text fallback",
                "note_html": "<p><strong>Formatted</strong> note</p>",
            }
        )

        # html2plaintext preserves emphasis using plain-text markers.
        self.assertEqual(line.name, "*Formatted* note")
        invoice_line_values = line._prepare_invoice_line()
        self.assertEqual(invoice_line_values["display_type"], "line_note")
        self.assertEqual(invoice_line_values["note_html"], line.note_html)

        sale_html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "sale.action_report_saleorder", order.ids
        )
        self.assertIn(b"<strong>Formatted</strong>", sale_html)

        invoice = self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": partner.id,
                "invoice_line_ids": [Command.create(invoice_line_values)],
            }
        )
        invoice_html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "account.account_invoices_without_payment", invoice.ids
        )
        self.assertIn(b"<strong>Formatted</strong>", invoice_html)

        line.write(
            {
                "note_html": "<p>Safe content</p><script>alert('x')</script>",
            }
        )
        self.assertNotIn("<script", line.note_html.lower())
        self.assertEqual(line.name, "Safe content")
