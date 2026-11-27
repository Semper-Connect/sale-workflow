HTML Notes on Sales and Invoices
================================

This addon preserves Odoo's standard plain-text note lines and adds one optional
formatted note per quotation/order and invoice.

Features
--------

* Keeps the standard **Add a note** control for ordinary plain-text notes.
* Adds a separate **Ajouter une note enrichie** control that opens the rich-text
  editor in a dialog. Reopening it edits the existing formatted note rather than
  creating a second one.
* Shows a rendered HTML preview in a dedicated document-form page.
* Copies the formatted note from a quotation/order to its generated invoice.
* Renders formatted content in the standard quotation/order and invoice QWeb
  reports.
* Keeps the standard plain-text line ``name`` synchronized for integrations.

The rich-text editor requires Odoo's ``web_editor`` addon. Odoo sanitizes HTML;
unsupported markup, inline styles, and external resources may be removed or
render differently in PDF.
