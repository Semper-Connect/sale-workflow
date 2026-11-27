# Copyright 2026 Semper-Connect
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "HTML Notes on Sales and Invoices",
    "summary": "Rich HTML editor and PDF rendering for section/note lines",
    "version": "18.0.1.0.8",
    "category": "Sales",
    "website": "https://github.com/OCA/sale-workflow",
    "author": "Semper-Connect, Odoo Community Association (OCA)",
    "license": "AGPL-3",
    "installable": True,
    "application": False,
    "depends": ["sale", "account", "web_editor", "project_todo", "sale_project"],
    "data": [
        "security/ir.model.access.csv",
        "views/html_note_wizard_views.xml",
        "views/sale_order_views.xml",
        "views/account_move_views.xml",
        "views/sale_order_portal_views.xml",
        "report/sale_order_report.xml",
        "report/account_move_report.xml",
    ],
}
