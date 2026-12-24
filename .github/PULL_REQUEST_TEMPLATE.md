name: Pull Request
description: Propose changes to the Duplicate File Remover project.
body:
  - type: textarea
    id: description
    attributes:
      label: Proposed Changes
      description: Explain what changes you are introducing.
      placeholder: Fixed bug X / Added feature Y.
    validations:
      required: true
  - type: checkboxes
    id: checklist
    attributes:
      label: Checklist
      options:
        - label: I have tested my changes locally by running `python app.py`.
          required: true
        - label: My changes adhere to the project's code style and standard library preference.
          required: true
