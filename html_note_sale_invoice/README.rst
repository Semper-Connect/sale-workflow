HTML Notes on Sales and Invoices
================================

This addon keeps Odoo's standard plain-text note lines and adds one optional
richly formatted note line per quotation/order and invoice.

Features
--------

* The standard **Ajouter une note** control remains available for ordinary
  plain-text note lines.
* The adjacent **Note enrichie** control opens the rich-text editor. It creates
  one HTML note line; using it again edits that same line instead of adding a
  duplicate.
* The rich note is appended to the lines initially. Use the sequence handle in
  the lines list to drag it to the desired position among products and notes.
* The HTML editor is also available when opening the note line in the form.
* A project task or personal To-do assigned to or followed by the current user
  can be selected as the source. Tasks from a project linked to the document
  appear first, and the task relation is kept on the document.
* The HTML is rendered in sequence in the quotation/invoice PDFs and in the
  quotation portal page. The invoice inherits the rich note from the quotation.
* Existing document-level notes are migrated to a single rich note line on
  upgrade. Legacy line notes remain in the document only once.
* Images uploaded in the editor stay linked to the rich note line. Odoo
  sanitizes HTML; unsupported markup or external resources may be removed or
  render differently in PDF.

The rich-text editor requires Odoo's ``web_editor`` and the task selector uses
``project_todo`` and ``sale_project``.
