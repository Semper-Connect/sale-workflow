from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestHtmlSaleNote(TransactionCase):
    def test_html_note_wizard_copy_sanitization_and_reports(self):
        partner = self.env["res.partner"].create({"name": "HTML note test"})
        order = self.env["sale.order"].create({"partner_id": partner.id})
        wizard = self.env["html.note.sale.invoice.wizard"].create(
            {
                "sale_order_id": order.id,
                "note_html": "<p><strong>Formatted</strong> note</p>",
            }
        )
        wizard.action_apply()
        line = order.order_line.filtered(lambda item: item.display_type == "line_note")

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

        invoice_wizard = self.env["html.note.sale.invoice.wizard"].create(
            {
                "account_move_id": invoice.id,
                "note_html": "<p><em>Invoice-only</em> note</p>",
            }
        )
        invoice_wizard.action_apply()
        invoice_note = invoice.invoice_line_ids.filtered(
            lambda item: item.display_type == "line_note" and item.note_html
        )[-1]
        self.assertIn("Invoice-only", invoice_note.note_html)

        edit_sale_wizard = self.env["html.note.sale.invoice.wizard"].create(
            {
                "sale_order_id": order.id,
                "sale_order_line_id": line.id,
                "note_html": "<p>Safe content</p><script>alert('x')</script>",
            }
        )
        edit_sale_wizard.action_apply()
        self.assertNotIn("<script", line.note_html.lower())
        self.assertEqual(line.name, "Safe content")
