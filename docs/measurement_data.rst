.. _chapter-measurementdata:

================
Measurement Data
================

| 本章では、soshinki-backend がデータベースに保存する計測データの項目を説明します。REST API の :ref:`latest <section-apifunctions-latest>` と :ref:`nearest <section-apifunctions-nearest>` は、この項目をそのまま返します。
| This chapter describes the items of the measurement data that soshinki-backend stores in the database. :ref:`latest <section-apifunctions-latest>` and :ref:`nearest <section-apifunctions-nearest>` of the REST API return these items as they are.

.. _section-measurementdata-storage:

How Messages Are Stored
=======================

| 取り込みサービス (ingest) は、MQTT トピック ``questar/soshinki/+/data_measure`` を購読し、カテゴリごとのテーブルに保存します。
| The ingest service subscribes to the MQTT topic ``questar/soshinki/+/data_measure`` and stores messages in a table per category.

.. list-table::
    :header-rows: 1
    :widths: 1, 3, 1, 1, 1

    * - Category
      - Topic
      - Message
      - Table
      - Hourly view
    * - noise
      - ``questar/soshinki/noise/data_measure``
      - ``data_chunk``
      - ``noise_readings``
      - ``noise_hourly``
    * - vibration
      - ``questar/soshinki/vibration/data_measure``
      - ``data_chunk``
      - ``vibration_readings``
      - ``vibration_hourly``
    * - weather
      - ``questar/soshinki/weather/data_measure``
      - ``data_sum``
      - ``weather_readings``
      - ``weather_hourly``

- | 騒音・振動: ``data_chunk`` 配列のエントリ 1 つ (約 1 秒ごとの計測値) が 1 行になります。
  | Noise and vibration: each entry of the ``data_chunk`` array (a reading of about every second) becomes one row.
- | 気象: ``data_sum`` メッセージ 1 つ (約 64 秒ごと) が 1 行になります。
  | Weather: each ``data_sum`` message (about every 64 seconds) becomes one row.
- | 時刻 ``time`` はエントリまたは ``data_sum`` の ``timestamp`` (ミリ秒単位の UNIX 時刻) から作ります。
  | The time ``time`` is made from ``timestamp`` (UNIX time in milliseconds) of the entry or of ``data_sum``.
- | メッセージの共通項目 (``device_id``, ``session_id``, ``device_data_type``, ``data_no``, ``data_key``, ``data_version``, ``data_aux``) は各行に付けて保存します。メッセージにない項目は ``null`` になります。
  | The common items of the message (``device_id``, ``session_id``, ``device_data_type``, ``data_no``, ``data_key``, ``data_version``, ``data_aux``) are stored with each row. Items missing from the message become ``null``.

| REST API が返す共通の項目は ``time``、``device_id``、``session_id``、``device_data_type`` です。
| The common items that the REST API returns are ``time``, ``device_id``, ``session_id`` and ``device_data_type``.

.. _section-measurementdata-noise:

noise
=====

.. list-table::
    :header-rows: 1
    :widths: 1, 2, 4

    * - Item
      - From (data_chunk entry)
      - Description
    * - ``lp``
      - ``Lp``
      - | 騒音レベル (瞬時値) [dB]
        | Sound level (instantaneous value) [dB]
    * - ``leq``
      - ``Leq``
      - | 計器が演算した等価騒音レベル [dB]。リオン [RION] (``noise1`` / ``noise2``) のみ、アコー [ACO] (``noise4``) では ``null``
        | Equivalent continuous sound level calculated by the meter [dB]. RION (``noise1`` / ``noise2``) only; ``null`` for ACO (``noise4``)
    * - ``le``
      - ``LE``
      - | 計器が演算した単発騒音暴露レベル [dB]。リオン [RION] のみ、アコー [ACO] では ``null``
        | Sound exposure level calculated by the meter [dB]. RION only; ``null`` for ACO

.. _section-measurementdata-vibration:

vibration
=========

.. list-table::
    :header-rows: 1
    :widths: 1, 2, 4

    * - Item
      - From (data_chunk entry)
      - Description
    * - ``lv``
      - ``Lv``
      - | Z 軸 (鉛直方向) の振動レベル (瞬時値) [dB]
        | Vibration level of Z axis (vertical) (instantaneous value) [dB]
    * - ``lveq``
      - ``Lveq``
      - | 計器が演算した Z 軸の等価振動レベル [dB]。リオン [RION] (``vibration1`` / ``vibration2``) のみ、アコー [ACO] (``vibration4``) では ``null``
        | Equivalent continuous vibration level of Z axis calculated by the meter [dB]. RION (``vibration1`` / ``vibration2``) only; ``null`` for ACO (``vibration4``)

.. note::

    | リオン [RION] の計器がエントリに含める ``L50`` は保存しません。WebSocket の ``*_l50`` の計算にだけ使います。
    | ``L50`` that RION meters include in the entries is not stored. It is used only to calculate ``*_l50`` on the WebSocket.

.. _section-measurementdata-weather:

weather
=======

| 項目名と意味は端末の ``data_sum`` と同じです (:fwdoc:`MQTT Messages の weather1/sum <mqtt_messages.html#section-mqttmessages-weather1>`)。各項目は端末の最小集計単位時間 (64 秒) 内の値です。
| The item names and meanings are the same as ``data_sum`` of the terminal (:fwdoc:`weather1/sum of MQTT Messages <mqtt_messages.html#section-mqttmessages-weather1>`). Each item is a value within the minimum aggregate unit time (64 seconds) of the terminal.

.. list-table::
    :header-rows: 1
    :widths: 2, 1, 4

    * - Item
      - Unit
      - Description
    * - ``wind_speed_latest``
      - m/s
      - | 風速の最新値
        | Latest wind speed
    * - ``wind_speed_average``
      - m/s
      - | 風速の平均値
        | Average wind speed
    * - ``wind_speed_l50``
      - m/s
      - | 風速の L50 (中央値)
        | L50 (median) wind speed
    * - ``wind_speed_max`` / ``wind_speed_max_time``
      - m/s
      - | 風速の最大値とその時刻
        | Maximum wind speed and its time
    * - ``wind_speed_min`` / ``wind_speed_min_time``
      - m/s
      - | 風速の最小値とその時刻
        | Minimum wind speed and its time
    * - ``gust_speed_latest`` / ``gust_speed_l50``
      - m/s
      - | 瞬間風速の最新値 / L50
        | Latest / L50 gust speed
    * - ``wind_direction_latest`` / ``wind_direction_l50``
      - | 度
        | degrees
      - | 風向の最新値 / L50 (0 〜 359、北が 0、時計回り)
        | Latest / L50 wind direction (0 to 359, north is 0, clockwise)
    * - ``temperature_latest`` / ``temperature_l50``
      - ℃
      - | 気温の最新値 / L50
        | Latest / L50 temperature
    * - ``humidity_latest`` / ``humidity_l50``
      - %
      - | 湿度の最新値 / L50
        | Latest / L50 humidity
    * - ``accumulation_rainfall_latest`` / ``accumulation_rainfall_l50``
      - mm
      - | 積算雨量の最新値 / L50
        | Latest / L50 accumulated rainfall
    * - ``uv_latest`` / ``uv_l50``
      - μW/cm²
      - | 紫外線量の最新値 / L50
        | Latest / L50 UV
    * - ``light_latest`` / ``light_l50``
      - lux
      - | 照度の最新値 / L50
        | Latest / L50 light illuminance

| ``wind_speed_max_time`` / ``wind_speed_min_time`` は、REST API では他の時刻と同じく ``time_output_format`` の文字列で返します。数値の項目は REST API では浮動小数点数 (例 ``68.0``) になります。
| ``wind_speed_max_time`` / ``wind_speed_min_time`` are returned by the REST API as strings in ``time_output_format``, like the other times. Numeric items are floating point numbers in the REST API (e.g. ``68.0``).

.. _section-measurementdata-dedup:

Duplicate Removal
=================

| 端末は QoS 1 で送信するため、同じメッセージが重複して届くことがあります。soshinki-backend は 2 段階で重複を除きます。
| Terminals publish with QoS 1, so the same message may be delivered more than once. soshinki-backend removes duplicates in two steps.

1. | メッセージ単位: (``device_id``, ``session_id``, ``device_data_type``, ``data_no``) の組がすでに届いていれば、そのメッセージは保存しません。
   | Per message: if the combination of (``device_id``, ``session_id``, ``device_data_type``, ``data_no``) has already arrived, the message is not stored.
2. | 行単位: (``device_id``, ``time``, ``device_data_type``) が同じ行は 1 つしか保存しません。
   | Per row: only one row is stored for the same (``device_id``, ``time``, ``device_data_type``).

| ``data_no`` は firmware の起動ごとに 1 に戻りますが、``session_id`` が起動ごとに変わるので、再起動後のメッセージが重複とみなされることはありません。
| ``data_no`` restarts at 1 every time the firmware starts, but ``session_id`` changes at every start, so messages after a restart are not taken as duplicates.

| WebSocket はデータベースを経由しないため、重複して届いたメッセージはそのまま配信されることがあります。
| The WebSocket does not go through the database, so a message delivered twice may be pushed twice.
