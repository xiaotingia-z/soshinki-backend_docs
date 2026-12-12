.. _chapter-websocket:

=========
WebSocket
=========

| 端末から届いた計測データをフロントエンドがリアルタイムに受け取るための WebSocket を用意しています。
| We provide a WebSocket for frontends to receive the measurement data from terminals in real time.

| soshinki-backend は端末の MQTT メッセージを受信するたびに、それを集計値 (``data_sum`` 形式) に変換して、接続中のクライアントへ push します。データベースは経由しません。
| Every time soshinki-backend receives an MQTT message from a terminal, it converts the message into aggregated values (``data_sum`` format) and pushes them to the connected clients. The database is not involved.

.. _section-websocket-endpoint:

/ws
===

*URL*
^^^^^

``wss://questar-net.dev/ws``

*Authentication*
^^^^^^^^^^^^^^^^

| ``WS_API_KEY`` (:ref:`Credentials <section-access-credentials>`) を、``X-Api-Key`` ヘッダーまたはクエリパラメータ ``api_key`` で渡します。ブラウザの WebSocket API はヘッダーを付けられないため、ブラウザではクエリパラメータを使います。
| Pass ``WS_API_KEY`` (:ref:`Credentials <section-access-credentials>`) in the ``X-Api-Key`` header or in the query parameter ``api_key``. The WebSocket API of browsers cannot set headers, so use the query parameter in browsers.

| キーが合わない場合は接続を拒否 (HTTP 403) します。
| If the key does not match, the connection is refused (HTTP 403).

*Query Parameters*
^^^^^^^^^^^^^^^^^^

.. list-table::
    :header-rows: 1
    :widths: 1, 1, 3

    * - Name
      - Required
      - Description
    * - ``api_key``
      - | ``X-Api-Key`` ヘッダーがなければ必須
        | Required without the ``X-Api-Key`` header
      - ``WS_API_KEY``
    * - ``device_id``
      - | 任意
        | Optional
      - | 指定した端末のメッセージだけを受け取ります (例 ``skz00010``)。省略時は全端末。
        | Receive the messages of the given terminal only (e.g. ``skz00010``). All terminals when omitted.
    * - ``category``
      - | 任意
        | Optional
      - | ``noise`` / ``vibration`` / ``weather`` のいずれか。指定したカテゴリのメッセージだけを受け取ります。省略時は全カテゴリ。それ以外の値は接続を拒否します。
        | One of ``noise`` / ``vibration`` / ``weather``. Receive the messages of the given category only. All categories when omitted. Any other value refuses the connection.

| 例 / Example: ``wss://questar-net.dev/ws?api_key=********&device_id=skz00010&category=noise``

*Direction*
^^^^^^^^^^^

| サーバーからクライアントへの一方向です。クライアントからのメッセージは使いません (送っても無視されます)。
| One way, from the server to the client. Messages from the client are not used (they are ignored if sent).

*Frequency*
^^^^^^^^^^^

| 端末の MQTT メッセージ 1 つにつき 1 回配信されます。リオン [RION] の騒音計・振動計では約 10 秒ごと、気象計 WH24C では約 64 秒ごとです (:fwdoc:`Parameters for measures <measure_parameters.html>`)。
| One frame is pushed per MQTT message from a terminal: about every 10 seconds for RION noise and vibration meters, and about every 64 seconds for the WH24C weather station (:fwdoc:`Parameters for measures <measure_parameters.html>`).

| クライアントの受信が遅れた場合は、1 クライアントあたり最新 100 フレームまでを保持し、それより古いフレームは捨てます。
| If a client falls behind, up to the latest 100 frames are kept per client, and older frames are dropped.

.. _section-websocket-format:

Message Format
==============

| 各フレームは以下の JSON オブジェクトです (旧版 aws_soshinki-backend の WebSocket と同じ形式)。
| Each frame is the following JSON object (the same format as the WebSocket of the old aws_soshinki-backend).

``{ "message": <event> }``

| ``<event>`` は端末メッセージの共通項目 (``device_id``, ``session_id``, ``device_data_type``, ``data_version``, ``data_no``, ``data_key``, ``data_aux``) と ``data_sum``、受信トピックを示す ``_context.topic`` を持ちます。共通項目の意味は :fwdoc:`MQTT Messages の Common Items <mqtt_messages.html#section-mqttmessages-common>` を参照してください。
| ``<event>`` has the common items of the terminal message (``device_id``, ``session_id``, ``device_data_type``, ``data_version``, ``data_no``, ``data_key``, ``data_aux``), ``data_sum``, and ``_context.topic`` showing the received topic. For the meaning of the common items, see :fwdoc:`Common Items of MQTT Messages <mqtt_messages.html#section-mqttmessages-common>`.

.. list-table::
    :header-rows: 1
    :widths: 2, 2, 3

    * - Terminal message (MQTT)
      - ``<event>.device_data_type``
      - ``<event>._context.topic``
    * - ``noise1/chunk``, ``noise2/chunk``, ``noise4/chunk``
      - :ref:`noise1/sum, noise2/sum, noise4/sum <section-websocket-noise>`
      - ``questar/soshinki/noise/data_measure``
    * - ``vibration1/chunk``, ``vibration2/chunk``, ``vibration4/chunk``
      - :ref:`vibration1/sum, vibration2/sum, vibration4/sum <section-websocket-vibration>`
      - ``questar/soshinki/vibration/data_measure``
    * - ``weather1/sum``
      - :ref:`weather1/sum <section-websocket-weather>`
      - ``questar/soshinki/weather/data_measure``

.. note::

    | WebSocket の時刻 (``timestamp``、``*_time``) は、ミリ秒単位の UNIX 時刻 (UTC) の数値です。REST API の :ref:`時刻設定 <section-httpapi-time>` の影響は受けません。
    | Times on the WebSocket (``timestamp``, ``*_time``) are numbers of UNIX time in milliseconds (UTC). They are not affected by the :ref:`time settings <section-httpapi-time>` of the REST API.

.. _section-websocket-noise:

noise\*/sum
^^^^^^^^^^^

*Example*

.. code-block:: json

    {
      "message": {
        "device_id": "skz00010",
        "session_id": "01a26896-b4a3-7459-b3e0-2a460c63a331",
        "device_data_type": "noise1/sum",
        "data_version": "20261028",
        "data_no": 41,
        "data_key": "dod",
        "data_aux": ["RION NL-42A"],
        "data_sum": {
          "timestamp": 1797051183289,
          "noise_latest": 38.3,
          "noise_leq_latest": 37.5,
          "noise_le_latest": 54.6,
          "noise_average": 38.6,
          "noise_l50": 36.75,
          "noise_max": 40.4,
          "noise_max_time": 1797051177272,
          "noise_min": 37.3,
          "noise_min_time": 1797051175272
        },
        "_context": { "topic": "questar/soshinki/noise/data_measure" }
      }
    }

*data_sum Items*

| ``data_chunk`` 内のエントリ (約 1 秒ごとの計測値) から計算します。計算方法は soshinki-firmware の ``data_sum`` と同じです。
| Calculated from the entries (readings of about every second) in ``data_chunk``, in the same way as ``data_sum`` of soshinki-firmware.

.. list-table::
    :header-rows: 1
    :widths: 2, 1, 4

    * - Name
      - Type
      - Description
    * - timestamp
      - number
      - | 最後のエントリの取得時刻。ミリ秒単位の UNIX 時刻 (UTC)
        | Time at which the last entry was acquired. UNIX time in milliseconds (UTC)
    * - noise_latest
      - number
      - | 最後のエントリの騒音レベル ``Lp`` [dB]
        | Sound level ``Lp`` of the last entry [dB]
    * - noise_leq_latest
      - number / null
      - | 最後のエントリの等価騒音レベル ``Leq`` [dB]。アコー [ACO] (``noise4``) では ``null``
        | Equivalent continuous sound level ``Leq`` of the last entry [dB]. ``null`` for ACO (``noise4``)
    * - noise_le_latest
      - number / null
      - | 最後のエントリの単発騒音暴露レベル ``LE`` [dB]。アコー [ACO] (``noise4``) では ``null``
        | Sound exposure level ``LE`` of the last entry [dB]. ``null`` for ACO (``noise4``)
    * - noise_average
      - number
      - | ``Lp`` の平均値 [dB] (0.1 単位に四捨五入)
        | Average of ``Lp`` [dB] (rounded to 0.1)
    * - noise_l50
      - number
      - | 時間率騒音レベル L50 (中央値) [dB] (0.05 単位)。リオン [RION] では各エントリの計器演算値 ``L50`` の中央値、アコー [ACO] では ``Lp`` の中央値
        | Percentile sound level L50 (median) [dB] (in 0.05 steps). For RION, the median of the ``L50`` values calculated by the meter in each entry; for ACO, the median of ``Lp``
    * - noise_max
      - number
      - | ``Lp`` の最大値 [dB]
        | Maximum of ``Lp`` [dB]
    * - noise_max_time
      - number
      - | ``noise_max`` の取得時刻 (同じ値が複数あれば最初のもの)。ミリ秒単位の UNIX 時刻 (UTC)
        | Time at which ``noise_max`` was acquired (the first one if the value occurs more than once). UNIX time in milliseconds (UTC)
    * - noise_min
      - number
      - | ``Lp`` の最小値 [dB]
        | Minimum of ``Lp`` [dB]
    * - noise_min_time
      - number
      - | ``noise_min`` の取得時刻 (同じ値が複数あれば最初のもの)。ミリ秒単位の UNIX 時刻 (UTC)
        | Time at which ``noise_min`` was acquired (the first one if the value occurs more than once). UNIX time in milliseconds (UTC)

.. _section-websocket-vibration:

vibration\*/sum
^^^^^^^^^^^^^^^

*Example*

.. code-block:: json

    {
      "message": {
        "device_id": "skz00010",
        "session_id": "01a26896-b4a3-7459-b3e0-2a460c63a331",
        "device_data_type": "vibration1/sum",
        "data_version": "20261028",
        "data_no": 41,
        "data_key": "dod",
        "data_aux": ["RION VM-55"],
        "data_sum": {
          "timestamp": 1797051183348,
          "vibration_latest": 30.8,
          "vibration_lveq_latest": 29.0,
          "vibration_average": 28.1,
          "vibration_l50": 27.2,
          "vibration_max": 30.8,
          "vibration_max_time": 1797051183348,
          "vibration_min": 26.0,
          "vibration_min_time": 1797051179348
        },
        "_context": { "topic": "questar/soshinki/vibration/data_measure" }
      }
    }

*data_sum Items*

| 騒音と同じ方法で、エントリの Z 軸 (鉛直方向) 振動レベル ``Lv`` から計算します。
| Calculated in the same way as noise, from the Z axis (vertical) vibration level ``Lv`` of the entries.

.. list-table::
    :header-rows: 1
    :widths: 2, 1, 4

    * - Name
      - Type
      - Description
    * - timestamp
      - number
      - | 最後のエントリの取得時刻。ミリ秒単位の UNIX 時刻 (UTC)
        | Time at which the last entry was acquired. UNIX time in milliseconds (UTC)
    * - vibration_latest
      - number
      - | 最後のエントリの振動レベル ``Lv`` [dB]
        | Vibration level ``Lv`` of the last entry [dB]
    * - vibration_lveq_latest
      - number / null
      - | 最後のエントリの等価振動レベル ``Lveq`` [dB]。アコー [ACO] (``vibration4``) では ``null``
        | Equivalent continuous vibration level ``Lveq`` of the last entry [dB]. ``null`` for ACO (``vibration4``)
    * - vibration_average
      - number
      - | ``Lv`` の平均値 [dB] (0.1 単位に四捨五入)
        | Average of ``Lv`` [dB] (rounded to 0.1)
    * - vibration_l50
      - number
      - | 時間率振動レベル L50 (中央値) [dB] (0.05 単位)。リオン [RION] では各エントリの計器演算値 ``L50`` の中央値、アコー [ACO] では ``Lv`` の中央値
        | Percentile vibration level L50 (median) [dB] (in 0.05 steps). For RION, the median of the ``L50`` values calculated by the meter in each entry; for ACO, the median of ``Lv``
    * - vibration_max
      - number
      - | ``Lv`` の最大値 [dB]
        | Maximum of ``Lv`` [dB]
    * - vibration_max_time
      - number
      - | ``vibration_max`` の取得時刻 (同じ値が複数あれば最初のもの)。ミリ秒単位の UNIX 時刻 (UTC)
        | Time at which ``vibration_max`` was acquired (the first one if the value occurs more than once). UNIX time in milliseconds (UTC)
    * - vibration_min
      - number
      - | ``Lv`` の最小値 [dB]
        | Minimum of ``Lv`` [dB]
    * - vibration_min_time
      - number
      - | ``vibration_min`` の取得時刻 (同じ値が複数あれば最初のもの)。ミリ秒単位の UNIX 時刻 (UTC)
        | Time at which ``vibration_min`` was acquired (the first one if the value occurs more than once). UNIX time in milliseconds (UTC)

.. _section-websocket-weather:

weather1/sum
^^^^^^^^^^^^

| 端末から受信した ``weather1/sum`` メッセージを、``_context`` を付けてそのまま配信します。``data_sum`` の各項目は :fwdoc:`MQTT Messages の weather1/sum <mqtt_messages.html#section-mqttmessages-weather1>` を参照してください。
| The ``weather1/sum`` message received from the terminal is pushed as it is, with ``_context`` added. For the items of ``data_sum``, see :fwdoc:`weather1/sum of MQTT Messages <mqtt_messages.html#section-mqttmessages-weather1>`.

*Example*

.. code-block:: json

    {
      "message": {
        "device_id": "skz00010",
        "session_id": "01a26896-b4a3-7459-b3e0-2a460c63a331",
        "device_data_type": "weather1/sum",
        "data_version": "20261028",
        "data_no": 1,
        "data_key": "wh",
        "data_aux": ["misol Weather Station WH24C"],
        "data_sum": {
          "timestamp": 1797051312668,
          "wind_speed_latest": 0.0,
          "wind_speed_average": 0.0,
          "wind_speed_l50": 0.0,
          "wind_speed_max": 0.0,
          "wind_speed_max_time": 1797051131042,
          "wind_speed_min": 0.0,
          "wind_speed_min_time": 1797051131042,
          "gust_speed_latest": 0.0,
          "gust_speed_l50": 0.0,
          "wind_direction_latest": 126,
          "wind_direction_l50": 126,
          "temperature_latest": 17.9,
          "temperature_l50": 17.9,
          "humidity_latest": 68,
          "humidity_l50": 68,
          "accumulation_rainfall_latest": 30.9,
          "accumulation_rainfall_l50": 30.9,
          "uv_latest": 6,
          "uv_l50": 6,
          "light_latest": 258,
          "light_l50": 258
        },
        "_context": { "topic": "questar/soshinki/weather/data_measure" }
      }
    }

.. _section-websocket-sample:

Client Sample Code
==================

JavaScript (browser)
^^^^^^^^^^^^^^^^^^^^

.. code-block:: javascript

    const WS_API_KEY = "********";   // ask the administrator of questar-net.dev
    const url = new URL("wss://questar-net.dev/ws");
    url.searchParams.set("api_key", WS_API_KEY);
    url.searchParams.set("device_id", "skz00010");     // optional

    let retryMs = 1000;

    function connect() {
        const socket = new WebSocket(url);

        socket.addEventListener("open", () => {
            console.log("WebSocket is connected.");
            retryMs = 1000;
        });

        socket.addEventListener("message", (event) => {
            const { message } = JSON.parse(event.data);
            const { device_data_type, data_sum } = message;
            const time = new Date(data_sum.timestamp).toLocaleString();

            if (device_data_type.startsWith("noise")) {
                console.log(`[${time}] Noise level = ${data_sum.noise_latest} dB`);
            } else if (device_data_type.startsWith("vibration")) {
                console.log(`[${time}] Vibration level = ${data_sum.vibration_latest} dB`);
            } else if (device_data_type.startsWith("weather")) {
                console.log(`[${time}] Temperature = ${data_sum.temperature_latest} °C`);
            }
        });

        // Reconnect with a growing interval (1 s to 30 s)
        socket.addEventListener("close", () => {
            console.log(`WebSocket is disconnected. Reconnecting in ${retryMs} ms`);
            setTimeout(connect, retryMs);
            retryMs = Math.min(retryMs * 2, 30000);
        });
    }

    connect();

Python
^^^^^^

.. code-block:: python

    # pip install websockets
    import asyncio
    import json

    import websockets

    WS_API_KEY = "********"   # ask the administrator of questar-net.dev


    async def main():
        url = "wss://questar-net.dev/ws?device_id=skz00010"
        async with websockets.connect(
            url, additional_headers={"X-Api-Key": WS_API_KEY}
        ) as ws:
            async for frame in ws:
                event = json.loads(frame)["message"]
                print(event["device_data_type"], event["data_sum"])


    asyncio.run(main())

.. note::

    | サーバーの再起動やネットワークの切断で接続が切れることがあります。常時表示する画面では、上の例のように自動で再接続してください。
    | The connection may be closed when the server restarts or the network is cut. For a screen that is always on, reconnect automatically as in the example above.
