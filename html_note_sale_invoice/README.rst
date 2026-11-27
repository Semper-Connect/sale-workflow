HTML Notes on Sales and Invoices
================================

This addon keeps Odoo's standard plain-text note lines and adds one optional
rich HTML note field directly to each quotation/order and invoice.

Features
--------

* The standard **Add a note** control continues to create ordinary note lines.
* The **Note enrichie** tab on the quotation/order and invoice forms contains
  the HTML editor itself. There is no separate preview page or dialog.
* There is one rich HTML field per document. It can be edited in place from the
  form, and the invoice inherits the quotation's rich note when generated.
* A project task or personal To-do assigned to the current user or followed by
  them can be selected as the source. Tasks from a project linked to the
  quotation/invoice are listed first; the source description prefills the HTML
  field and the task relation remains linked to the document.
* The rich note is rendered in the quotation PDF and portal page, and in the
  invoice PDF. The standard plain-text note lines remain separate.
* On upgrade, existing HTML note lines are moved into the document's rich note
  field (multiple legacy notes are combined in sequence) to preserve their
  content without rendering them twice.
* Uploaded images remain attached to the document; Odoo sanitizes HTML and
  unsupported markup or remote resources may be removed or render differently in
  PDF.

The rich-text editor requires Odoo's ``web_editor`` and the task selector uses
``project_todo`` and ``sale_project``.
