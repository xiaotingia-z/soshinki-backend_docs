.. _chapter-apiparameters:

==================
Parameter Examples
==================

.. _section-apiparameters-bucket:

bucket
======

| :ref:`aggregate <section-apifunctions-aggregate>` の ``bucket`` と、設定 ``bucket_default`` に指定できる値です。URL ではスペースを ``%20`` にします (例 ``bucket=1%20minute``)。
| Values that can be given as ``bucket`` of :ref:`aggregate <section-apifunctions-aggregate>` and as the setting ``bucket_default``. Write the space as ``%20`` in URLs (e.g. ``bucket=1%20minute``).

.. list-table::
    :header-rows: 1
    :widths: 1, 3

    * - Value
      - Description
    * - ``1 minute``
      - | 1 分
        | 1 minute
    * - ``5 minutes``
      - | 5 分
        | 5 minutes
    * - ``15 minutes``
      - | 15 分
        | 15 minutes
    * - ``1 hour``
      - | 1 時間
        | 1 hour
    * - ``6 hours``
      - | 6 時間 (現地時刻の 0 時・6 時・12 時・18 時から)
        | 6 hours (from 0, 6, 12 and 18 o'clock local time)
    * - ``1 day``
      - | 1 日 (現地時刻の 0 時から)
        | 1 day (from midnight local time)

.. _section-apiparameters-datetime:

Date-time
=========

| ``start`` / ``end`` (:ref:`aggregate <section-apifunctions-aggregate>`) と ``time`` (:ref:`nearest <section-apifunctions-nearest>`) には ISO 8601 形式の日時を指定します。タイムゾーンを付けない場合は、設定 ``time_zone`` の現地時刻とみなします。URL では ``+`` を ``%2B`` にします。
| Give an ISO 8601 date-time as ``start`` / ``end`` (:ref:`aggregate <section-apifunctions-aggregate>`) and ``time`` (:ref:`nearest <section-apifunctions-nearest>`). Without a time zone, it is read as local time of the setting ``time_zone``. Write ``+`` as ``%2B`` in URLs.

.. list-table::
    :header-rows: 1
    :widths: 2, 3

    * - Notation
      - Description
    * - ``2026-12-12T10:00:00``
      - | ``time_zone`` の現地時刻で 2026/12/12 10:00:00 (``UTC+9`` なら日本時間)
        | 2026/12/12 10:00:00 local time of ``time_zone`` (Japan time for ``UTC+9``)
    * - ``2026-12-12T10:00:00.500``
      - | ミリ秒付き
        | With milliseconds
    * - ``2026-12-12 10:00:00``
      - | ``T`` の代わりにスペースも可 (URL では ``%20``)
        | A space instead of ``T`` is also accepted (``%20`` in URLs)
    * - ``2026-12-12T01:00:00Z``
      - | UTC で 2026/12/12 01:00:00 (日本時間 10:00:00)
        | 2026/12/12 01:00:00 UTC (10:00:00 Japan time)
    * - ``2026-12-12T10:00:00+09:00``
      - | UTC+9 で 2026/12/12 10:00:00 (URL では ``2026-12-12T10:00:00%2B09:00``)
        | 2026/12/12 10:00:00 at UTC+9 (``2026-12-12T10:00:00%2B09:00`` in URLs)

*Period Examples of aggregate*

.. list-table::
    :header-rows: 1
    :widths: 3, 2

    * - Query
      - Period
    * - ``bucket=1%20hour`` (``start``, ``end``, ``hours`` omitted)
      - | 現在までの 24 時間を 1 時間ごと
        | The last 24 hours up to now, per hour
    * - ``bucket=1%20minute&hours=1``
      - | 現在までの 1 時間を 1 分ごと
        | The last hour up to now, per minute
    * - ``bucket=1%20hour&start=2026-12-12T00:00:00&end=2026-12-13T00:00:00``
      - | 2026/12/12 の 1 日を 1 時間ごと (24 行)
        | The day 2026/12/12, per hour (24 rows)
    * - ``bucket=1%20day&start=2026-12-01T00:00:00&end=2027-01-01T00:00:00``
      - | 2026 年 12 月の 1 か月を 1 日ごと (31 行)
        | December 2026, per day (31 rows)
    * - ``bucket=1%20day&start=2026-12-07T00:00:00&end=2026-12-14T00:00:00``
      - | 2026/12/7 (月) 〜 12/13 (日) の 1 週間を 1 日ごと
        | One week from Mon 2026/12/7 to Sun 12/13, per day
    * - ``bucket=1%20minute&start=2026-12-12T10:00:00&end=2026-12-12T10:10:00``
      - | 2026/12/12 10:00 〜 10:10 を 1 分ごと (10 行)
        | 2026/12/12 10:00 to 10:10, per minute (10 rows)

| ``end`` の時刻は含みません。1 日分なら ``end`` を翌日の 0 時にします。
| The time of ``end`` is not included. For one day, set ``end`` to midnight of the next day.

.. _section-apiparameters-timezone:

time_zone
=========

| 設定 ``time_zone`` に指定できる値です。範囲は UTC-12 〜 UTC+14 です。
| Values that can be given as the setting ``time_zone``. The range is UTC-12 to UTC+14.

.. list-table::
    :header-rows: 1
    :widths: 1, 3

    * - Value
      - Description
    * - ``UTC+9``
      - | 日本標準時 (既定値)
        | Japan Standard Time (default)
    * - ``UTC``
      - | 協定世界時
        | Coordinated Universal Time
    * - ``UTC+10``
      - | オーストラリア東部標準時 (シドニー、夏時間なし)
        | Australian Eastern Standard Time (Sydney, without daylight saving time)
    * - ``UTC-4``
      - | 例: 米国東部夏時間
        | e.g. US Eastern Daylight Time
    * - ``UTC+5:30``
      - | 分単位のオフセット (インド標準時)
        | Offset with minutes (India Standard Time)

.. note::

    | ``time_zone`` は固定の UTC オフセットです。夏時間の自動切り替えはありません。
    | ``time_zone`` is a fixed UTC offset. Daylight saving time is not switched automatically.

.. _section-apiparameters-timeoutputformat:

time_output_format
==================

| 設定 ``time_output_format`` で使える文字です。それ以外の英字は ``'T'`` のように ``'`` で囲みます。英字以外 (``-``、``:``、``/``、スペースなど) はそのまま出力されます。
| Letters that can be used in the setting ``time_output_format``. Enclose any other letters in ``'``, as in ``'T'``. Characters other than letters (``-``, ``:``, ``/``, spaces, etc.) are output as they are.

.. list-table::
    :header-rows: 1
    :widths: 1, 3, 1

    * - Letters
      - Description
      - Example
    * - ``yyyy``
      - | 西暦 4 桁
        | Year, 4 digits
      - ``2026``
    * - ``yy``
      - | 西暦下 2 桁
        | Year, last 2 digits
      - ``26``
    * - ``MM`` / ``M``
      - | 月 (2 桁 / ゼロ埋めなし)
        | Month (2 digits / without zero padding)
      - ``06`` / ``6``
    * - ``dd`` / ``d``
      - | 日 (2 桁 / ゼロ埋めなし)
        | Day (2 digits / without zero padding)
      - ``05`` / ``5``
    * - ``HH`` / ``H``
      - | 時 0 〜 23 (2 桁 / ゼロ埋めなし)
        | Hour 0 to 23 (2 digits / without zero padding)
      - ``09`` / ``9``
    * - ``mm``
      - | 分 (2 桁)
        | Minute (2 digits)
      - ``07``
    * - ``ss``
      - | 秒 (2 桁)
        | Second (2 digits)
      - ``03``
    * - ``SSS``
      - | ミリ秒 (3 桁)
        | Millisecond (3 digits)
      - ``250``
    * - ``XXX``
      - | UTC オフセット (コロン付き)
        | UTC offset (with a colon)
      - ``+09:00``
    * - ``Z``
      - | UTC オフセット (コロンなし)
        | UTC offset (without a colon)
      - ``+0900``

*Format Examples*

.. list-table::
    :header-rows: 1
    :widths: 2, 2

    * - time_output_format
      - Output
    * - ``yyyy-MM-dd HH:mm:ss.SSS`` (default)
      - ``2026-12-12 13:56:13.769``
    * - ``yyyy-MM-dd HH:mm:ss``
      - ``2026-12-12 13:56:13``
    * - ``yyyy-MM-dd'T'HH:mm:ss.SSSXXX``
      - ``2026-12-12T13:56:13.769+09:00``
    * - ``yyyy/M/d H:mm``
      - ``2026/12/12 13:56``
