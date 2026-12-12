# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------

project = 'soshinki-backend'
copyright = '2024-2026, Questar Inc'
author = 'Yasuo Tomita'
version = '1.0'
release = '1.0.0'

# -- General configuration ---------------------------------------------------

extensions = [
    'sphinx.ext.extlinks',
    'sphinxcontrib.httpdomain',
]

templates_path = ['_templates']
exclude_patterns = ['_build', '.venv', 'Thumbs.db', '.DS_Store']

root_doc = 'index'

language = 'ja'

# Links to the soshinki-firmware documentation, e.g.
#   :fwdoc:`MQTT Messages <mqtt_messages.html>`
extlinks = {
    'fwdoc': ('https://soshinki-firmware.readthedocs.io/ja/latest/%s', '%s'),
}

# -- Options for HTML output -------------------------------------------------

html_theme = 'conestack'
html_title = 'soshinki-backend documentation'
html_static_path = ['_static']
