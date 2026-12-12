.. _chapter-apifunctions:

=============
API Functions
=============

| 各エンドポイントの詳細です。例の ``X-Api-Key`` の値は伏字にしています (:ref:`Credentials <section-access-credentials>`)。例の応答は、時刻設定が既定値 (``UTC+9``、``yyyy-MM-dd HH:mm:ss.SSS``) のときのものです。
| Details of each endpoint. The values of ``X-Api-Key`` in the examples are masked (:ref:`Credentials <section-access-credentials>`). The example responses are those with the default time settings (``UTC+9``, ``yyyy-MM-dd HH:mm:ss.SSS``).

.. _section-apifunctions-health:

health
======

.. http:get:: /health

    | サーバーとデータベースの死活確認。API キーは不要です。
    | Health check of the server and the database. No API key is needed.

    **Request Example**

    .. sourcecode:: http

        GET /health HTTP/1.1
        Host: questar-net.dev

    **Response Example**

    .. sourcecode:: http

        HTTP/1.1 200 OK
        Content-Type: application/json

        {"status": "ok"}

    :statuscode 200: Success

.. _section-apifunctions-config:

config
======

.. _section-apifunctions-config-get:

GET /api/config
---------------

.. http:get:: /api/config

    | 現在の :ref:`時刻設定 <section-httpapi-time>` を取得します。
    | Gets the current :ref:`time settings <section-httpapi-time>`.

    **Request Example**

    .. sourcecode:: http

        GET /api/config HTTP/1.1
        Host: questar-net.dev
        X-Api-Key: ********

    **Response Example**

    .. sourcecode:: http

        HTTP/1.1 200 OK
        Content-Type: application/json

        {
          "time_zone": "UTC+9",
          "time_output_format": "yyyy-MM-dd HH:mm:ss.SSS",
          "bucket_default": "1 hour"
        }

    :reqheader X-Api-Key: ``API_KEY``
    :>json string time_zone: | UTC オフセット
                             | UTC offset
    :>json string time_output_format: | 応答の時刻の書式
                                      | Format of times in responses
    :>json string bucket_default: | ``aggregate`` の既定の集計単位
                                  | Default bucket of ``aggregate``
    :statuscode 200: Success
    :statuscode 401: Invalid or missing ``X-Api-Key``

.. _section-apifunctions-config-put:

PUT /api/config
---------------

.. http:put:: /api/config

    | :ref:`時刻設定 <section-httpapi-time>` の一部またはすべてを変更します。変更はデータベースに保存され、サーバーの再起動後も有効です。応答は変更後の全設定値です。
    | Changes some or all of the :ref:`time settings <section-httpapi-time>`. The change is stored in the database and stays after the server restarts. The response is all settings after the change.

    .. warning::

        | 設定は全利用者に共通です。本番サーバーの設定を変更する前に、``questar-net.dev`` の管理者に確認してください。
        | The settings are shared by all users. Check with the administrator of ``questar-net.dev`` before changing the settings of the production server.

    **Request Example**

    .. sourcecode:: http

        PUT /api/config HTTP/1.1
        Host: questar-net.dev
        X-Api-Key: ********
        Content-Type: application/json

        {"time_zone": "UTC+9", "time_output_format": "yyyy-MM-dd HH:mm:ss"}

    **Response Example**

    .. sourcecode:: http

        HTTP/1.1 200 OK
        Content-Type: application/json

        {
          "time_zone": "UTC+9",
          "time_output_format": "yyyy-MM-dd HH:mm:ss",
          "bucket_default": "1 hour"
        }

    :reqheader X-Api-Key: ``API_KEY``
    :reqheader Content-Type: application/json
    :<json string time_zone: | (任意) UTC オフセット。``UTC+9``、``UTC-4``、``UTC+5:30``、``UTC`` の形 (UTC-12 〜 UTC+14)
                             | (optional) UTC offset in the form ``UTC+9``, ``UTC-4``, ``UTC+5:30``, ``UTC`` (UTC-12 to UTC+14)
    :<json string time_output_format: | (任意) 時刻の書式 (:ref:`time_output_format <section-apiparameters-timeoutputformat>`)
                                      | (optional) Format of times (:ref:`time_output_format <section-apiparameters-timeoutputformat>`)
    :<json string bucket_default: | (任意) :ref:`bucket <section-apiparameters-bucket>` のいずれか
                                  | (optional) One of :ref:`bucket <section-apiparameters-bucket>`
    :statuscode 200: Success
    :statuscode 400: | 未知のキー、または不正な値
                     | Unknown key or invalid value
    :statuscode 401: Invalid or missing ``X-Api-Key``

    **Error Example**

    .. sourcecode:: http

        HTTP/1.1 400 Bad Request
        Content-Type: application/json

        {"detail": "time_zone must look like 'UTC+9', 'UTC-4' or 'UTC+5:30', got 'JST'"}

.. _section-apifunctions-devices:

devices
=======

.. http:get:: /api/devices

    | データを受信した端末の一覧を、端末・カテゴリごとに返します。
    | Returns the list of terminals whose data has been received, per terminal and category.

    **Request Example**

    .. sourcecode:: http

        GET /api/devices HTTP/1.1
        Host: questar-net.dev
        X-Api-Key: ********

    **Response Example**

    .. sourcecode:: http

        HTTP/1.1 200 OK
        Content-Type: application/json

        [
          {"device_id": "skz00010", "category": "noise",     "last_seen": "2026-12-12 13:56:13.769", "rows": 240},
          {"device_id": "skz00010", "category": "vibration", "last_seen": "2026-12-12 13:56:13.845", "rows": 240},
          {"device_id": "skz00010", "category": "weather",   "last_seen": "2026-12-12 13:55:12.668", "rows": 1}
        ]

    :reqheader X-Api-Key: ``API_KEY``
    :>jsonarr string device_id: | 端末 ID
                                | Terminal ID
    :>jsonarr string category: ``noise`` / ``vibration`` / ``weather``
    :>jsonarr string last_seen: | 最後の計測データの時刻
                                | Time of the last measurement data
    :>jsonarr number rows: | 保存されている計測データの件数
                           | Number of stored measurement data rows
    :statuscode 200: Success
    :statuscode 401: Invalid or missing ``X-Api-Key``

.. _section-apifunctions-latest:

latest
======

.. http:get:: /api/(category)/latest

    | 最新の計測データ (生データ) を返します。``device_id`` を指定するとその端末の直近 ``limit`` 件を新しい順に、省略すると端末ごとの最新 1 件を返します。
    | Returns the latest measurement data (raw data). With ``device_id``, the latest ``limit`` rows of that terminal, newest first; without it, the latest row of every terminal.

    | 騒音・振動は約 1 秒ごとの計測値 1 件が 1 行、気象は端末の ``data_sum`` メッセージ 1 つが 1 行です。項目は :ref:`Measurement Data <chapter-measurementdata>` を参照してください。
    | For noise and vibration, one row is one reading of about every second; for weather, one row is one ``data_sum`` message of the terminal. For the items, see :ref:`Measurement Data <chapter-measurementdata>`.

    **Request Example**

    .. sourcecode:: http

        GET /api/noise/latest?device_id=skz00010&limit=2 HTTP/1.1
        Host: questar-net.dev
        X-Api-Key: ********

    **Response Example**

    .. sourcecode:: http

        HTTP/1.1 200 OK
        Content-Type: application/json

        [
          {
            "time": "2026-12-12 13:56:13.769",
            "device_id": "skz00010",
            "session_id": "01a26896-b4a3-7459-b3e0-2a460c63a331",
            "device_data_type": "noise1/chunk",
            "lp": 37.1,
            "leq": 39.3,
            "le": 63.1
          },
          {
            "time": "2026-12-12 13:56:12.761",
            "device_id": "skz00010",
            "session_id": "01a26896-b4a3-7459-b3e0-2a460c63a331",
            "device_data_type": "noise1/chunk",
            "lp": 41.1,
            "leq": 39.3,
            "le": 63.1
          }
        ]

    :param category: ``noise`` / ``vibration`` / ``weather``
    :query string device_id: | (任意) 端末 ID
                             | (optional) Terminal ID
    :query int limit: | (任意) 件数 1 〜 100、既定 1。``device_id`` を指定したときだけ有効
                      | (optional) Number of rows 1 to 100, default 1. Used only with ``device_id``
    :reqheader X-Api-Key: ``API_KEY``
    :>jsonarr string time: | 計測時刻
                           | Measurement time
    :>jsonarr string device_id: | 端末 ID
                                | Terminal ID
    :>jsonarr string session_id: | firmware の起動ごとの ID (UUID v7)
                                 | ID of each firmware start (UUID v7)
    :>jsonarr string device_data_type: | 例 ``noise1/chunk``
                                       | e.g. ``noise1/chunk``
    :>jsonarr number ...: | カテゴリごとの計測項目 (:ref:`noise <section-measurementdata-noise>` / :ref:`vibration <section-measurementdata-vibration>` / :ref:`weather <section-measurementdata-weather>`)
                          | Measurement items per category (:ref:`noise <section-measurementdata-noise>` / :ref:`vibration <section-measurementdata-vibration>` / :ref:`weather <section-measurementdata-weather>`)
    :statuscode 200: Success
    :statuscode 401: Invalid or missing ``X-Api-Key``
    :statuscode 404: Unknown ``category``
    :statuscode 422: | ``limit`` が範囲外
                     | ``limit`` out of range

.. _section-apifunctions-nearest:

nearest
=======

.. http:get:: /api/(category)/nearest

    | 指定日時 ``time`` に最も近い計測データ (生データ) を 1 件返します。前後が同じ距離なら早い方を返します。グラフ上でクリックした時刻の値を表示する場合などに使います。
    | Returns the one measurement data (raw data) closest to the given time ``time``. If the ones before and after are at the same distance, the earlier one is returned. Use it, for example, to show the value at the time clicked on a graph.

    | 応答はオブジェクト 1 つ (配列ではない) で、先頭に ``device_id``・``device_type`` があり、以降は :ref:`latest <section-apifunctions-latest>` と同じ項目です。
    | The response is one object (not an array). It starts with ``device_id`` and ``device_type``, followed by the same items as :ref:`latest <section-apifunctions-latest>`.

    **Request Example**

    .. sourcecode:: http

        GET /api/noise/nearest?device_id=skz00010&time=2026-12-12T13:55:00 HTTP/1.1
        Host: questar-net.dev
        X-Api-Key: ********

    **Response Example**

    .. sourcecode:: http

        HTTP/1.1 200 OK
        Content-Type: application/json

        {
          "device_id": "skz00010",
          "device_type": "noise1",
          "time": "2026-12-12 13:54:59.576",
          "session_id": "01a26896-b4a3-7459-b3e0-2a460c63a331",
          "device_data_type": "noise1/chunk",
          "lp": 37.5,
          "leq": 39.5,
          "le": 61.7
        }

    :param category: ``noise`` / ``vibration`` / ``weather``
    :query string device_id: | (必須) 端末 ID
                             | (required) Terminal ID
    :query string time: | (必須) 日時 (:ref:`Date-time <section-apiparameters-datetime>`)。タイムゾーンなしは ``time_zone`` 設定の時刻
                        | (required) Date-time (:ref:`Date-time <section-apiparameters-datetime>`). Without a time zone, it is a time of the ``time_zone`` setting
    :reqheader X-Api-Key: ``API_KEY``
    :>json string device_type: | ``device_data_type`` の ``/`` より前 (例 ``noise1``)
                               | ``device_data_type`` before ``/`` (e.g. ``noise1``)
    :statuscode 200: Success
    :statuscode 401: Invalid or missing ``X-Api-Key``
    :statuscode 404: | 未知の ``category``、またはその端末のデータがない
                     | Unknown ``category``, or no data of the terminal
    :statuscode 422: | ``device_id`` / ``time`` がない、または ``time`` の形式が違う
                     | ``device_id`` / ``time`` is missing, or ``time`` has a wrong format

.. _section-apifunctions-aggregate:

aggregate
=========

.. http:get:: /api/(category)/aggregate

    | 生データを ``bucket`` ごとの時間帯に区切って集計します。集計単位と期間を自由に指定できます。結果は時間帯の古い順です。データのない時間帯の行はありません。
    | Aggregates raw data per time bucket of ``bucket``. Any bucket and period can be given. The result is in order of the oldest bucket first. There are no rows for buckets without data.

    - | 騒音・振動: ``Lp`` / ``Lv`` の平均・最小・最大と、最小・最大を記録した時刻、時間率レベル L5 / L10 / L50 / L90 / L95
      | Noise and vibration: average, minimum and maximum of ``Lp`` / ``Lv``, the times of the minimum and the maximum, and percentile levels L5 / L10 / L50 / L90 / L95
    - | 気象: ``data_sum`` の各数値項目の平均・最小・最大 (項目名は ``<data_sum 項目名>_avg`` / ``_min`` / ``_max``)
      | Weather: average, minimum and maximum of each numeric item of ``data_sum`` (item names are ``<data_sum item name>_avg`` / ``_min`` / ``_max``)

    **Request Example**

    .. sourcecode:: http

        GET /api/noise/aggregate?device_id=skz00010&bucket=1%20minute&start=2026-12-12T13:52:00&end=2026-12-12T13:54:00 HTTP/1.1
        Host: questar-net.dev
        X-Api-Key: ********

    **Response Example**

    .. sourcecode:: http

        HTTP/1.1 200 OK
        Content-Type: application/json

        [
          {
            "n": 46,
            "device_id": "skz00010",
            "device_type": "noise1",
            "bucket": "2026-12-12 13:52:00.000",
            "lp_avg": 37.1,
            "lp_min": 35.2,
            "lp_min_time": "2026-12-12 13:52:36.216",
            "lp_max": 40.4,
            "lp_max_time": "2026-12-12 13:52:25.192",
            "lp_l5": 40.2,
            "lp_l10": 39.3,
            "lp_l50": 36.7,
            "lp_l90": 35.5,
            "lp_l95": 35.4
          },
          {
            "n": 60,
            "device_id": "skz00010",
            "device_type": "noise1",
            "bucket": "2026-12-12 13:53:00.000",
            "lp_avg": 40.3,
            "lp_min": 37.7,
            "lp_min_time": "2026-12-12 13:53:00.280",
            "lp_max": 49.9,
            "lp_max_time": "2026-12-12 13:53:16.313",
            "lp_l5": 43.5,
            "lp_l10": 42.4,
            "lp_l50": 40.1,
            "lp_l90": 38.1,
            "lp_l95": 37.9
          }
        ]

    :param category: ``noise`` / ``vibration`` / ``weather``
    :query string device_id: | (必須) 端末 ID
                             | (required) Terminal ID
    :query string bucket: | (任意) 集計単位 (:ref:`bucket <section-apiparameters-bucket>`)。既定は ``bucket_default`` 設定
                          | (optional) Bucket (:ref:`bucket <section-apiparameters-bucket>`). Default: the ``bucket_default`` setting
    :query string start: | (任意) 期間の開始日時 (この時刻を含む)。省略時は ``end`` の ``hours`` 時間前
                         | (optional) Start of the period (inclusive). Default: ``hours`` hours before ``end``
    :query string end: | (任意) 期間の終了日時 (この時刻を含まない)。省略時は現在時刻
                       | (optional) End of the period (exclusive). Default: now
    :query int hours: | (任意) ``start`` を省略したときの期間 [時間] 1 〜 8784、既定 24
                      | (optional) Period [hours] used when ``start`` is omitted, 1 to 8784, default 24
    :reqheader X-Api-Key: ``API_KEY``
    :>jsonarr number n: | 時間帯内の計測データ件数
                        | Number of measurement data rows in the bucket
    :>jsonarr string device_id: | 端末 ID
                                | Terminal ID
    :>jsonarr string device_type: | ``device_data_type`` の ``/`` より前 (例 ``noise1``)
                                  | ``device_data_type`` before ``/`` (e.g. ``noise1``)
    :>jsonarr string bucket: | 時間帯の開始時刻
                             | Start time of the bucket
    :>jsonarr number lp_avg: | (騒音) ``Lp`` の平均 [dB] (0.1 単位に四捨五入)。振動は ``lv_avg``
                             | (noise) Average of ``Lp`` [dB] (rounded to 0.1). ``lv_avg`` for vibration
    :>jsonarr number lp_min: | (騒音) ``Lp`` の最小 [dB]。振動は ``lv_min``
                             | (noise) Minimum of ``Lp`` [dB]. ``lv_min`` for vibration
    :>jsonarr string lp_min_time: | (騒音) ``lp_min`` の時刻 (同じ値が複数あれば最も早い時刻)。振動は ``lv_min_time``
                                  | (noise) Time of ``lp_min`` (the earliest one on ties). ``lv_min_time`` for vibration
    :>jsonarr number lp_max: | (騒音) ``Lp`` の最大 [dB]。振動は ``lv_max``
                             | (noise) Maximum of ``Lp`` [dB]. ``lv_max`` for vibration
    :>jsonarr string lp_max_time: | (騒音) ``lp_max`` の時刻 (同じ値が複数あれば最も早い時刻)。振動は ``lv_max_time``
                                  | (noise) Time of ``lp_max`` (the earliest one on ties). ``lv_max_time`` for vibration
    :>jsonarr number lp_l5: | (騒音) 時間率レベル L5、L10、L50、L90、L95 (``lp_l5`` 〜 ``lp_l95``) [dB] (0.1 単位に四捨五入)。振動は ``lv_l5`` 〜 ``lv_l95``
                            | (noise) Percentile levels L5, L10, L50, L90, L95 (``lp_l5`` to ``lp_l95``) [dB] (rounded to 0.1). ``lv_l5`` to ``lv_l95`` for vibration
    :statuscode 200: Success
    :statuscode 400: | ``bucket`` が選択肢にない
                     | ``bucket`` not in the choices
    :statuscode 401: Invalid or missing ``X-Api-Key``
    :statuscode 404: Unknown ``category``
    :statuscode 422: | ``device_id`` がない、日時の形式が違う、``hours`` が範囲外
                     | ``device_id`` is missing, a wrong date-time format, or ``hours`` out of range

.. note::

    - | 時間率レベル Ln は、時間帯内の値の (100 − n) パーセンタイルを線形補間で求めた値です (PostgreSQL の ``percentile_cont``、``numpy.percentile(values, 100 - n, method="linear")`` と同じ)。時間帯内の件数が 20 未満のときは ``null`` です。
      | The percentile level Ln is the (100 − n)th percentile of the values in the bucket with linear interpolation (PostgreSQL ``percentile_cont``, the same as ``numpy.percentile(values, 100 - n, method="linear")``). It is ``null`` when the bucket has fewer than 20 rows.
    - | 平均値 (``*_avg``) と時間率レベル (``*_l5`` 〜 ``*_l95``) は 0.1 単位に四捨五入します。最小値・最大値は計測値そのままです。
      | Averages (``*_avg``) and percentile levels (``*_l5`` to ``*_l95``) are rounded to 0.1. Minimums and maximums are the readings as they are.
    - | ``6 hours`` / ``1 day`` などの時間帯は、``time_zone`` 設定の現地時刻 0 時を起点に区切ります。
      | Buckets such as ``6 hours`` / ``1 day`` are aligned to local midnight of the ``time_zone`` setting.
    - | 騒音・振動の生データは 1 時間あたり約 3,600 行あります。長い期間を細かい ``bucket`` で集計すると応答に時間がかかるので、期間に合った ``bucket`` を選んでください。
      | Raw noise and vibration data has about 3,600 rows per hour. Aggregating a long period with a small ``bucket`` takes time, so choose a ``bucket`` that fits the period.

*Weather Response Example*

.. code-block:: json

    [
      {
        "n": 1,
        "device_id": "skz00010",
        "device_type": "weather1",
        "bucket": "2026-12-12 13:00:00.000",
        "wind_speed_latest_avg": 0.0,
        "wind_speed_latest_min": 0.0,
        "wind_speed_latest_max": 0.0,
        "wind_speed_average_avg": 0.0,
        "wind_speed_average_min": 0.0,
        "wind_speed_average_max": 0.0,
        "...": "...",
        "temperature_latest_avg": 17.9,
        "temperature_latest_min": 17.9,
        "temperature_latest_max": 17.9,
        "...": "...",
        "light_l50_avg": 258.0,
        "light_l50_min": 258.0,
        "light_l50_max": 258.0
      }
    ]

| 気象の集計対象は ``wind_speed_latest`` / ``_average`` / ``_l50`` / ``_max`` / ``_min``、``gust_speed_latest`` / ``_l50``、``wind_direction_latest`` / ``_l50``、``temperature_latest`` / ``_l50``、``humidity_latest`` / ``_l50``、``accumulation_rainfall_latest`` / ``_l50``、``uv_latest`` / ``_l50``、``light_latest`` / ``_l50`` の 19 項目です。
| The aggregated weather items are the 19 items ``wind_speed_latest`` / ``_average`` / ``_l50`` / ``_max`` / ``_min``, ``gust_speed_latest`` / ``_l50``, ``wind_direction_latest`` / ``_l50``, ``temperature_latest`` / ``_l50``, ``humidity_latest`` / ``_l50``, ``accumulation_rainfall_latest`` / ``_l50``, ``uv_latest`` / ``_l50`` and ``light_latest`` / ``_l50``.

.. _section-apifunctions-hourly:

hourly
======

.. http:get:: /api/(category)/hourly

    | 事前計算済みの時間別集計 (TimescaleDB の継続集計) を読むので、``aggregate`` より高速です。現在の 1 時間もリアルタイムに集計して含めます。結果は時間帯の古い順です。
    | Reads the pre-computed hourly aggregation (TimescaleDB continuous aggregate), so it is faster than ``aggregate``. The current hour is also aggregated in real time and included. The result is in order of the oldest bucket first.

    | 騒音・振動の項目は ``bucket=1 hour`` の :ref:`aggregate <section-apifunctions-aggregate>` と同じです。気象は項目が異なります (下記)。
    | The noise and vibration items are the same as :ref:`aggregate <section-apifunctions-aggregate>` with ``bucket=1 hour``. Weather has different items (below).

    **Request Example**

    .. sourcecode:: http

        GET /api/noise/hourly?device_id=skz00010&hours=24 HTTP/1.1
        Host: questar-net.dev
        X-Api-Key: ********

    **Response Example**

    .. sourcecode:: http

        HTTP/1.1 200 OK
        Content-Type: application/json

        [
          {
            "n": 240,
            "device_id": "skz00010",
            "device_type": "noise1",
            "bucket": "2026-12-12 13:00:00.000",
            "lp_avg": 38.7,
            "lp_min": 35.2,
            "lp_min_time": "2026-12-12 13:52:36.216",
            "lp_max": 49.9,
            "lp_max_time": "2026-12-12 13:53:16.313",
            "lp_l5": 42.0,
            "lp_l10": 41.2,
            "lp_l50": 38.4,
            "lp_l90": 36.6,
            "lp_l95": 36.0
          }
        ]

    :param category: ``noise`` / ``vibration`` / ``weather``
    :query string device_id: | (必須) 端末 ID
                             | (required) Terminal ID
    :query int hours: | (任意) 現在から遡る期間 [時間] 1 〜 8784、既定 24
                      | (optional) Period back from now [hours], 1 to 8784, default 24
    :reqheader X-Api-Key: ``API_KEY``
    :statuscode 200: Success
    :statuscode 401: Invalid or missing ``X-Api-Key``
    :statuscode 404: Unknown ``category``
    :statuscode 422: | ``device_id`` がない、``hours`` が範囲外
                     | ``device_id`` is missing, or ``hours`` out of range

.. note::

    - | 時間率レベルは 1 時間ごとの値です。複数時間をまとめた値が必要なときは ``aggregate`` を使ってください。
      | The percentile levels are values per hour. Use ``aggregate`` when you need values over several hours.
    - | 1 時間の区切りは UTC の正時です。``time_zone`` が 1 時間単位でない場合 (例 ``UTC+5:30``)、現地の正時とずれます。
      | The hours are aligned to UTC. If ``time_zone`` is not in whole hours (e.g. ``UTC+5:30``), they do not match the local hours.

*Weather Response Example*

| 気象の ``hourly`` は、風速を端末の ``wind_speed_average`` / ``_min`` / ``_max`` から、そのほかを各 ``*_latest`` から集計します。
| ``hourly`` of weather aggregates the wind speed from the terminal's ``wind_speed_average`` / ``_min`` / ``_max``, and the others from each ``*_latest``.

.. code-block:: json

    [
      {
        "n": 1,
        "device_id": "skz00010",
        "device_type": "weather1",
        "bucket": "2026-12-12 13:00:00.000",
        "wind_speed_avg": 0.0, "wind_speed_min": 0.0, "wind_speed_max": 0.0,
        "gust_speed_avg": 0.0, "gust_speed_min": 0.0, "gust_speed_max": 0.0,
        "wind_direction_avg": 126.0, "wind_direction_min": 126.0, "wind_direction_max": 126.0,
        "temperature_avg": 17.9, "temperature_min": 17.9, "temperature_max": 17.9,
        "humidity_avg": 68.0, "humidity_min": 68.0, "humidity_max": 68.0,
        "accumulation_rainfall_avg": 30.9, "accumulation_rainfall_min": 30.9, "accumulation_rainfall_max": 30.9,
        "uv_avg": 6.0, "uv_min": 6.0, "uv_max": 6.0,
        "light_avg": 258.0, "light_min": 258.0, "light_max": 258.0
      }
    ]
