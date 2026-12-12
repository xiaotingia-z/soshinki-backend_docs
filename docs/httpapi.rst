.. _chapter-httpapi:

========
REST API
========

| 保存済みの計測データをフロントエンドから検索・取得するための REST API (HTTP/JSON) を用意しています。
| We provide a REST API (HTTP/JSON) for frontends to search and get the stored measurement data.

| 端末から届いた計測データは、取り込みサービス (ingest) がデータベース (TimescaleDB) へ継続的に保存します。本 API は、リクエストのパラメータからデータベースへのクエリを組み立てて実行し、その結果を JSON で返します。
| The ingest service continuously stores the measurement data from terminals in the database (TimescaleDB). This API builds a database query from the request parameters, runs it, and returns the result in JSON.

.. _section-httpapi-common:

Common Rules
============

*Base URL*
^^^^^^^^^^

``https://questar-net.dev``

*Authentication*
^^^^^^^^^^^^^^^^

| ``GET /health`` を除くすべてのエンドポイントで、``X-Api-Key: <API_KEY>`` ヘッダーが必要です (:ref:`Credentials <section-access-credentials>`)。
| Every endpoint except ``GET /health`` requires the ``X-Api-Key: <API_KEY>`` header (:ref:`Credentials <section-access-credentials>`).

*Category*
^^^^^^^^^^

| パスの ``{category}`` には ``noise`` (騒音)、``vibration`` (振動)、``weather`` (気象) のいずれかを指定します。
| Give one of ``noise``, ``vibration`` and ``weather`` as ``{category}`` in the path.

*Response*
^^^^^^^^^^

| 応答は ``Content-Type: application/json`` の JSON です。データがない場合、一覧を返す API は空の配列 ``[]`` を返します。
| Responses are JSON with ``Content-Type: application/json``. When there is no data, APIs that return a list return an empty array ``[]``.

| 値のない項目 (計器が送らない項目など) は ``null`` です。
| Items without a value (such as items that the meter does not send) are ``null``.

*Swagger UI*
^^^^^^^^^^^^

| 自動生成の API ドキュメント (OpenAPI) を ``https://questar-net.dev/docs`` で閲覧できます。Swagger UI から API を試す場合は、右上の Authorize ではなく、各 API の ``x-api-key`` 欄に ``API_KEY`` を入力します。
| The automatically generated API documentation (OpenAPI) is at ``https://questar-net.dev/docs``. To try an API from the Swagger UI, enter ``API_KEY`` in the ``x-api-key`` field of each API, not in Authorize at the top right.

.. _section-httpapi-time:

Time Settings
=============

| REST API の時刻の扱いは、サーバー側の 3 つの設定値で決まります。フロントエンドでタイムゾーンの変換をしなくて済むよう、サーバーで一括して設定します (旧版 aws_soshinki-backend の ``config.set`` に相当)。設定は :ref:`GET /api/config <section-apifunctions-config-get>` で取得し、:ref:`PUT /api/config <section-apifunctions-config-put>` で変更します。
| How the REST API handles times is decided by three settings on the server. They are set once on the server so that frontends need not convert time zones (equivalent to ``config.set`` of the old aws_soshinki-backend). Get the settings with :ref:`GET /api/config <section-apifunctions-config-get>` and change them with :ref:`PUT /api/config <section-apifunctions-config-put>`.

.. list-table::
    :header-rows: 1
    :widths: 2, 2, 4

    * - Key
      - Default
      - Description
    * - ``time_zone``
      - ``UTC+9``
      - | UTC オフセット。応答の時刻はすべてこのオフセットの現地時刻で返します。リクエストの日時 (``start`` / ``end`` / ``time``) をタイムゾーンなしで渡すと、このオフセットの時刻とみなします。
        | UTC offset. Every time in responses is the local time of this offset. Request date-times (``start`` / ``end`` / ``time``) without a time zone are read as times of this offset.
    * - ``time_output_format``
      - ``yyyy-MM-dd HH:mm:ss.SSS``
      - | 応答の時刻の書式
        | Format of times in responses
    * - ``bucket_default``
      - ``1 hour``
      - | :ref:`aggregate <section-apifunctions-aggregate>` で ``bucket`` を省略したときの集計単位
        | Bucket used by :ref:`aggregate <section-apifunctions-aggregate>` when ``bucket`` is omitted

| 指定できる値は :ref:`Parameter Examples <chapter-apiparameters>` を参照してください。
| For the values that can be given, see :ref:`Parameter Examples <chapter-apiparameters>`.

.. note::

    | 設定は全利用者に共通です。変更するとすべてのフロントエンドの表示に影響します。
    | The settings are shared by all users. Changing them affects every frontend.

.. _section-httpapi-errors:

Errors
======

| エラーの応答は ``{"detail": ...}`` の形の JSON です。
| Error responses are JSON in the form ``{"detail": ...}``.

.. list-table::
    :header-rows: 1
    :widths: 1, 4

    * - Status
      - Case
    * - 400
      - | パラメータの値が不正 (``bucket`` が選択肢にない、``PUT /api/config`` の値が不正など)
        | Invalid parameter value (``bucket`` not in the choices, invalid values for ``PUT /api/config``, etc.)
    * - 401
      - | ``X-Api-Key`` がない、または値が違う
        | No ``X-Api-Key``, or a wrong value
    * - 403
      - | サーバーに ``API_KEY`` が設定されていない
        | ``API_KEY`` is not set on the server
    * - 404
      - | 未知の ``{category}``、または ``nearest`` で該当端末のデータがない
        | Unknown ``{category}``, or no data of the terminal for ``nearest``
    * - 422
      - | 必須パラメータがない、型や範囲が違う (``limit`` が 100 を超える、日時の形式が違うなど)。``detail`` は項目ごとのエラーの配列です
        | A required parameter is missing, or the type or range is wrong (``limit`` over 100, a wrong date-time format, etc.). ``detail`` is an array of errors per item

.. code-block:: json

    {"detail": "unknown category 'foo'. choose from ['noise', 'vibration', 'weather']"}

.. code-block:: json

    {"detail": [{"type": "missing", "loc": ["query", "device_id"], "msg": "Field required", "input": null}]}

.. _section-httpapi-endpoints:

Endpoints
=========

.. list-table::
    :header-rows: 1
    :widths: 2, 4

    * - Method / Path
      - Description
    * - :ref:`GET /health <section-apifunctions-health>`
      - | 死活確認 (API キー不要)
        | Health check (no API key)
    * - :ref:`GET /api/config <section-apifunctions-config-get>`
      - | 時刻設定の取得
        | Get the time settings
    * - :ref:`PUT /api/config <section-apifunctions-config-put>`
      - | 時刻設定の変更
        | Change the time settings
    * - :ref:`GET /api/devices <section-apifunctions-devices>`
      - | データを受信した端末の一覧 (カテゴリ別の最終受信時刻と件数)
        | List of terminals whose data has been received (last received time and row count per category)
    * - :ref:`GET /api/{category}/latest <section-apifunctions-latest>`
      - | 最新の計測データ
        | Latest measurement data
    * - :ref:`GET /api/{category}/nearest <section-apifunctions-nearest>`
      - | 指定日時に最も近い計測データ 1 件
        | The one measurement data closest to a given time
    * - :ref:`GET /api/{category}/aggregate <section-apifunctions-aggregate>`
      - | 任意の集計単位・期間での集計 (平均・最小・最大・時間率レベル)
        | Aggregation with any bucket and period (average, minimum, maximum, percentile levels)
    * - :ref:`GET /api/{category}/hourly <section-apifunctions-hourly>`
      - | 事前計算済みの時間別集計 (高速)
        | Pre-computed hourly aggregation (fast)

*Functions*
^^^^^^^^^^^

.. toctree::
    :maxdepth: 2

    ./api_functions

*Parameter Examples*
^^^^^^^^^^^^^^^^^^^^

.. toctree::
    :maxdepth: 2

    ./api_parameters
