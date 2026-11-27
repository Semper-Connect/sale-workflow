HTML Notes on Sales and Invoices
================================

This addon adds one optional rich-text note per quotation/order and per
invoice, alongside Odoo's standard plain-text note lines.

Features
--------

* Keeps the standard **Add a note** control for ordinary plain-text notes.
* Adds a separate **Ajouter une note enrichie** control that opens the rich-text
  editor in a dialog.
* Reopening the rich-note editor edits the existing formatted note rather than
  creating a duplicate. A plain note can also be selected and converted to the
  single formatted note.
* Copies a quotation's formatted note to its generated invoice.
* Renders formatted content in the standard quotation/order and invoice QWeb
  reports.
* Keeps the standard plain-text ``name`` synchronized for integrations.

The rich-text editor requires Odoo's ``web_editor`` addon. Odoo sanitizes HTML;
unsupported markup, inline styles, and external resources may be removed or
render differently in PDF.
