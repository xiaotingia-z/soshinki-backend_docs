.. _chapter-serversetup:

============
Server Setup
============

| 本章では、soshinki-backend を動かす方法を説明します。フロントエンドの開発には本番サーバー ``questar-net.dev`` を使えますが、手元で試験用の soshinki-backend を動かすこともできます。
| This chapter describes how to run soshinki-backend. You can use the production server ``questar-net.dev`` for frontend development, but you can also run a soshinki-backend for testing on your own machine.

.. note::

    | `soshinki-backend <https://github.com/questar-ac/soshinki-backend>`_ のソースコードは非公開の Git リポジトリにあります。利用には、``questar-net.dev`` の管理者からリポジトリへのアクセス権を受けてください。
    | The source code of `soshinki-backend <https://github.com/questar-ac/soshinki-backend>`_ is in a private Git repository. To use it, get access to the repository from the administrator of ``questar-net.dev``.

.. _section-serversetup-local:

Local Test Server
=================

*Requirements*
^^^^^^^^^^^^^^

- Docker Engine and Docker Compose v2.24 or later
- | Python 3 (デバイスシミュレータを使う場合)
  | Python 3 (to use the device simulator)

*Start*
^^^^^^^

.. code-block:: bash

    git clone https://github.com/questar-ac/soshinki-backend.git
    cd soshinki-backend
    cp .env.example .env      # set API_KEY and WS_API_KEY
    docker compose up -d --build
    docker compose logs -f ingest

| 起動すると、手元で以下を使えます。
| After the start, the following are available on your machine.

.. list-table::
    :header-rows: 1
    :widths: 2, 3

    * - Interface
      - URL
    * - REST API
      - ``http://localhost:8000/api/...``
    * - WebSocket
      - ``ws://localhost:8000/ws``
    * - Swagger UI
      - ``http://localhost:8000/docs``
    * - MQTT broker (plain TCP)
      - ``localhost:1883``
    * - Database (PostgreSQL)
      - ``localhost:5432``

| API キーは ``.env`` の ``API_KEY`` / ``WS_API_KEY`` に設定した値です。データベースは初回起動時に ``db/init/*.sql`` で自動的に作成されます。
| The API keys are the values set as ``API_KEY`` / ``WS_API_KEY`` in ``.env``. The database is created automatically by ``db/init/*.sql`` at the first start.

*Test Data*
^^^^^^^^^^^

| 計器や端末がなくても、デバイスシミュレータで 3 カテゴリのダミーデータを送れます。
| Without measures or terminals, the device simulator can send dummy data of the three categories.

.. code-block:: bash

    pip install -r tools/requirements.txt
    python tools/simulate_device.py       # publishes to localhost:1883

.. list-table::
    :header-rows: 1
    :widths: 1, 1, 3

    * - Environment variable
      - Default
      - Description
    * - ``MQTT_HOST`` / ``MQTT_PORT``
      - ``localhost`` / ``1883``
      - | 送信先の MQTT ブローカー
        | MQTT broker to publish to
    * - ``DEVICE_ID``
      - ``skz00010``
      - | 送信する端末 ID
        | Terminal ID to send as
    * - ``INTERVAL``
      - ``5``
      - | 送信間隔 [秒]
        | Publish interval [seconds]
    * - ``CHUNK_SIZE``
      - ``10``
      - | ``data_chunk`` 1 つあたりのエントリ数
        | Number of entries per ``data_chunk``

| 実際の端末 (soshinki-firmware) から手元の MQTT ブローカーへ送ることもできます (:fwdoc:`soshinki-firmware の Installation <installation.html>`)。
| A real terminal (soshinki-firmware) can also send to the local MQTT broker (:fwdoc:`Installation of soshinki-firmware <installation.html>`).

*Stop*
^^^^^^

.. code-block:: bash

    docker compose down       # keeps the data
    docker compose down -v    # deletes the data too

.. _section-serversetup-production:

Production Server
=================

| 本番サーバー ``questar-net.dev`` は、``docker-compose.yml`` に本番用の ``docker-compose.prod.yml`` を重ねて動かしています。
| The production server ``questar-net.dev`` runs ``docker-compose.yml`` with the production overlay ``docker-compose.prod.yml``.

.. code-block:: text

                  Internet
                     |
       +-------------+------------------+
       | 443 (HTTPS)                    | 8883 (MQTT over TLS)
       v                                v
     caddy -- /api/*, /ws, /docs --> api:8000 <-- mosquitto:1883 --> ingest
       |   -- /monitor/, /apitest/ (static files)        ^              |
       |                                                 |              v
       +-- Let's Encrypt certificate ---(copied)---------+         timescaledb

.. list-table::
    :header-rows: 1
    :widths: 1, 4

    * - Port
      - Use
    * - 80
      - | Let's Encrypt の証明書取得 (HTTP は HTTPS へ転送)
        | Getting Let's Encrypt certificates (HTTP is redirected to HTTPS)
    * - 443
      - | REST API、WebSocket、Swagger UI、Web フロントエンド (HTTPS)
        | REST API, WebSocket, Swagger UI and web frontends (HTTPS)
    * - 8883
      - | 端末向け MQTT (TLS + ユーザー名・パスワード認証)
        | MQTT for terminals (TLS + user name and password authentication)

- | Caddy が Let's Encrypt の証明書を自動で取得・更新します。Mosquitto も同じ証明書を使います (毎日、更新があればコピーして再起動)。端末はルート CA に ISRG Root X1 を使って接続します。
  | Caddy gets and renews Let's Encrypt certificates automatically. Mosquitto uses the same certificate (copied and restarted daily when it has been renewed). Terminals connect with ISRG Root X1 as the root CA.
- | Web フロントエンドへのリクエストでは、Caddy が API キーを付けて api へ中継します。API キーはブラウザに渡りません。
  | For requests from the web frontends, Caddy adds the API keys and relays them to the api. The API keys never reach the browser.
- | API キー、MQTT のパスワード、Web フロントエンドのパスワードはサーバーの ``.env`` などに設定します。値は ``questar-net.dev`` の管理者が管理しています。
  | The API keys, the MQTT passwords and the web frontend passwords are set in ``.env`` and other files on the server. Their values are managed by the administrator of ``questar-net.dev``.

| 本番サーバーの構築・更新手順は、`soshinki-backend リポジトリの README.md <https://github.com/questar-ac/soshinki-backend/blob/main/README.md>`_ を参照してください。
| For how to build and update the production server, see `README.md in the soshinki-backend repository <https://github.com/questar-ac/soshinki-backend/blob/main/README.md>`_.
