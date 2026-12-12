.. _chapter-overview:

========
Overview
========

.. _section-overview-system:

System Overview
===============

| 「ソウシンキ」は、建設現場などに設置した騒音計・振動計・簡易気象計の計測データを収集・管理する IoT システムです。
| Soshinki is an IoT system that collects and manages measurement data from noise meters, vibration meters and weather stations installed at construction sites and other places.

| システムは以下の 2 つのソフトウェアで構成されます。
| The system consists of the following two pieces of software.

.. list-table::
    :header-rows: 1
    :widths: 1, 3

    * - Software
      - Role
    * - soshinki-firmware
      - | 端末 (Raspberry Pi 4 Model B) 上で 24 時間稼働し、シリアル接続された計器から計測データを取得して、MQTT クライアントとしてサーバーへ送信します。
        | Runs 24/7 on the terminal (Raspberry Pi 4 Model B), acquires measurement data from the serially connected measures and sends it to the server as an MQTT client.
    * - soshinki-backend
      - | MQTT ブローカーとして端末からの計測データを受信してデータベースへ保存し、フロントエンド向けに WebSocket (リアルタイムデータ) と RESTful API (蓄積・集計データ) を提供します (本ドキュメントの対象)。
        | Receives measurement data from terminals as an MQTT broker, stores it in a database, and provides a WebSocket interface (realtime data) and a RESTful API (stored and aggregated data) for frontends (the subject of this document).

.. code-block:: text

    [Terminal: Raspberry Pi 4 Model B]

      Noise meter -------+
      Vibration meter ---+--(serial)--> soshinki-firmware
      Weather station ---+                      |
                                                | MQTT over TLS (port 8883)
                                                v
    [Server: soshinki-backend  https://questar-net.dev]

                                     Mosquitto (MQTT broker)
                                        |               |
                                        v               v
                                     ingest        api: WebSocket /ws ------+
                                        |                                    |  realtime
                                        v                                    v
                                   TimescaleDB --> api: REST API /api/* --> Frontend
                                                                  stored / aggregated

.. _section-overview-backend:

What soshinki-backend does
==========================

1. | 端末が送信する MQTT メッセージ (トピック ``questar/soshinki/+/data_measure``) を受信します。
   | It receives the MQTT messages that terminals publish (topic ``questar/soshinki/+/data_measure``).
2. | 受信したメッセージを、重複を除いて TimescaleDB (PostgreSQL) に保存します (:ref:`Measurement Data <chapter-measurementdata>`)。
   | It stores the received messages in TimescaleDB (PostgreSQL), removing duplicates (:ref:`Measurement Data <chapter-measurementdata>`).
3. | 受信したメッセージを集計値 (``data_sum`` 形式) に変換して、接続中の WebSocket クライアントへ即時に配信します (:ref:`WebSocket <chapter-websocket>`)。
   | It converts each received message into aggregated values (``data_sum`` format) and pushes them to the connected WebSocket clients at once (:ref:`WebSocket <chapter-websocket>`).
4. | 保存した計測データの検索・集計結果を REST API で返します (:ref:`REST API <chapter-httpapi>`)。
   | It returns search and aggregation results of the stored measurement data through the REST API (:ref:`REST API <chapter-httpapi>`).
5. | リアルタイムモニタ画面と API テスト画面の 2 つの Web フロントエンドを配信します (:ref:`Web Frontends <chapter-frontends>`)。
   | It serves two web frontends, the realtime monitor page and the API test page (:ref:`Web Frontends <chapter-frontends>`).

| フロントエンドは端末と直接通信しません。端末のデータはすべて soshinki-backend を経由して取得します。
| Frontends do not communicate with terminals directly. All terminal data is obtained through soshinki-backend.

.. _section-overview-components:

Components
==========

| soshinki-backend は Docker Compose で動く以下のサービスで構成されます。
| soshinki-backend consists of the following services running on Docker Compose.

.. list-table::
    :header-rows: 1
    :widths: 1, 2, 3

    * - Service
      - Technology
      - Role
    * - mosquitto
      - Eclipse Mosquitto 2
      - | MQTT ブローカー。端末向けに 8883 番ポート (TLS + パスワード認証) を公開します。
        | MQTT broker. Opens port 8883 (TLS + password authentication) for terminals.
    * - ingest
      - Python, aiomqtt, asyncpg
      - | MQTT メッセージを購読し、データベースへ保存します。
        | Subscribes to the MQTT messages and stores them in the database.
    * - timescaledb
      - TimescaleDB (PostgreSQL 16)
      - | 計測データの保存と、時間別の継続集計 (continuous aggregate)。外部には公開しません。
        | Stores measurement data and keeps hourly continuous aggregates. Not exposed to the outside.
    * - api
      - Python, FastAPI, uvicorn
      - | REST API (``/api/*``) と WebSocket (``/ws``) を提供します。
        | Provides the REST API (``/api/*``) and the WebSocket (``/ws``).
    * - caddy
      - Caddy 2
      - | HTTPS (443 番ポート) の入口。Let's Encrypt の証明書を自動取得し、API と Web フロントエンドを配信します。
        | HTTPS (port 443) entrance. Obtains Let's Encrypt certificates automatically and serves the API and the web frontends.

.. _section-overview-devicetypes:

Device Data Types
=================

| 端末が送信するデータは ``device_data_type`` (``<計器種別>/<データ種別>``) で区別されます。soshinki-backend が扱う種別は以下のとおりです。
| Data sent by terminals is distinguished by ``device_data_type`` (``<device type>/<data type>``). soshinki-backend handles the following types.

.. list-table::
    :header-rows: 1
    :widths: 1, 2, 1, 1

    * - Category
      - Measures
      - From terminal (MQTT)
      - To frontend (WebSocket)
    * - noise
      - | ``noise1``: リオン [RION] NL-42A, NL-52A
        | ``noise2``: リオン [RION] NL-43, NL-53
        | ``noise4``: アコー [ACO] TYPE3666 内蔵騒音計
      - ``noise*/chunk``
      - ``noise*/sum``
    * - vibration
      - | ``vibration1``: リオン [RION] VM-55
        | ``vibration2``: リオン [RION] VM-57
        | ``vibration4``: アコー [ACO] TYPE3666 内蔵振動計
      - ``vibration*/chunk``
      - ``vibration*/sum``
    * - weather
      - | ``weather1``: misol Weather Station WH24C
      - ``weather1/sum``
      - ``weather1/sum``

| 端末が送信するメッセージの詳細は :fwdoc:`soshinki-firmware の MQTT Messages <mqtt_messages.html>` を参照してください。
| For details of the messages that terminals send, see :fwdoc:`MQTT Messages of soshinki-firmware <mqtt_messages.html>`.

.. note::

    | 騒音・振動の端末は約 1 秒ごとの計測値を ``data_chunk`` (配列) にまとめて送信し、集計値 (``sum``) は送信しません。WebSocket の ``noise*/sum`` / ``vibration*/sum`` は soshinki-backend が ``data_chunk`` から計算したものです。
    | Noise and vibration terminals send their readings of about every second bundled in ``data_chunk`` (an array), and do not send aggregated values (``sum``). ``noise*/sum`` / ``vibration*/sum`` on the WebSocket are calculated by soshinki-backend from ``data_chunk``.

.. _section-overview-interfaces:

Interfaces for Frontends
========================

.. list-table::
    :header-rows: 1
    :widths: 1, 2, 3

    * - Interface
      - URL
      - Use
    * - :ref:`WebSocket <chapter-websocket>`
      - ``wss://questar-net.dev/ws``
      - | 端末から届いた計測データをリアルタイムに受け取る
        | Receive measurement data from terminals in real time
    * - :ref:`REST API <chapter-httpapi>`
      - ``https://questar-net.dev/api/...``
      - | 保存済みの計測データ (最新値・指定時刻の値・集計値) を取得する
        | Get stored measurement data (latest values, the value at a given time, aggregated values)
    * - Swagger UI
      - ``https://questar-net.dev/docs``
      - | REST API の自動生成ドキュメント (OpenAPI)
        | Automatically generated documentation of the REST API (OpenAPI)
    * - :ref:`Web Frontends <chapter-frontends>`
      - | ``https://questar-net.dev/monitor/``
        | ``https://questar-net.dev/apitest/``
      - | リアルタイムモニタ画面、API テスト画面
        | Realtime monitor page, API test page

| 接続に必要な API キーなどは :ref:`Server and Authentication <chapter-access>` を参照してください。
| For the API keys and other credentials required for connection, see :ref:`Server and Authentication <chapter-access>`.
