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
* Lets the user choose a project task or personal To-do assigned to them or
  followed by them. Its description is copied into the formatted note and a
  Many2one relation keeps the source task linked to the order and invoice.
* Shows the linked source and a rendered HTML preview in a dedicated document
  form page.
* Copies the rich note and source relation from the quotation/order to its
  generated invoice.
* Keeps the standard plain-text line ``name`` synchronized for integrations.

The rich-text editor requires Odoo's ``web_editor`` and ``project_todo`` addons.
Odoo sanitizes HTML; unsupported markup, inline styles, and external resources
may be removed or render differently in PDF.
