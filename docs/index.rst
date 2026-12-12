.. soshinki-backend documentation master file.

================================
soshinki-backend documentation
================================

| 本ドキュメントは、騒音・振動・気象計測システム (「ソウシンキ」) のサーバーバックエンド `soshinki-backend <https://github.com/questar-ac/soshinki-backend>`_ について記載します。
| This is the documentation of `soshinki-backend <https://github.com/questar-ac/soshinki-backend>`_, the server backend of the noise, vibration and weather measurement system (Soshinki).

| フロントエンドを開発する方は、まず :ref:`Overview <chapter-overview>` と :ref:`Server and Authentication <chapter-access>` をお読みください。リアルタイムデータは :ref:`WebSocket <chapter-websocket>`、蓄積・集計データは :ref:`REST API <chapter-httpapi>` で取得します。
| If you develop a frontend, start with :ref:`Overview <chapter-overview>` and :ref:`Server and Authentication <chapter-access>`. Get realtime data from the :ref:`WebSocket <chapter-websocket>`, and stored and aggregated data from the :ref:`REST API <chapter-httpapi>`.

| 端末ファームウェアについては :fwdoc:`soshinki-firmware のドキュメント <index.html>` を参照してください。
| For the terminal firmware, see the :fwdoc:`soshinki-firmware documentation <index.html>`.

Contents
--------

.. toctree::
    :maxdepth: 2
    :caption: Getting started

    ./overview
    ./access

.. toctree::
    :maxdepth: 3
    :caption: Web interface

    ./websocket
    ./httpapi
    ./frontends

.. toctree::
    :maxdepth: 2
    :caption: Data

    ./measurement_data

.. toctree::
    :maxdepth: 2
    :caption: Server

    ./server_setup
