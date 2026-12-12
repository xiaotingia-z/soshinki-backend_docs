.. _chapter-access:

=========================
Server and Authentication
=========================

.. _section-access-server:

Server
======

| 本番の soshinki-backend は、ドメイン ``questar-net.dev`` の VPS 上で 24 時間稼働しています。通信はすべて TLS で暗号化されます。
| The production soshinki-backend runs 24/7 on a VPS at the domain ``questar-net.dev``. All communication is encrypted with TLS.

.. list-table::
    :header-rows: 1
    :widths: 2, 3, 2

    * - Endpoint
      - URL
      - Credentials
    * - REST API
      - ``https://questar-net.dev/api/...``
      - ``X-Api-Key: <API_KEY>``
    * - Health check
      - ``https://questar-net.dev/health``
      - | 不要
        | None
    * - WebSocket
      - ``wss://questar-net.dev/ws``
      - | ``X-Api-Key: <WS_API_KEY>`` または ``?api_key=<WS_API_KEY>``
        | ``X-Api-Key: <WS_API_KEY>`` or ``?api_key=<WS_API_KEY>``
    * - Swagger UI (OpenAPI)
      - | ``https://questar-net.dev/docs``
        | ``https://questar-net.dev/openapi.json``
      - | 閲覧は不要、API の実行には ``API_KEY``
        | None to view, ``API_KEY`` to try the API
    * - :ref:`Realtime monitor <section-frontends-monitor>`
      - ``https://questar-net.dev/monitor/?device_id=<device_id>``
      - | ユーザー名とパスワード (Basic 認証)
        | User name and password (Basic authentication)
    * - :ref:`API test page <section-frontends-apitest>`
      - ``https://questar-net.dev/apitest/``
      - | ユーザー名とパスワード (Basic 認証)
        | User name and password (Basic authentication)
    * - MQTT broker (for terminals)
      - ``mqtts://questar-net.dev:8883``
      - | MQTT ユーザー名とパスワード
        | MQTT user name and password

.. note::

    | データベース (5432)、API サーバー本体 (8000)、平文の MQTT (1883) は外部に公開していません。
    | The database (5432), the API server itself (8000) and plain MQTT (1883) are not exposed to the outside.

.. _section-access-credentials:

Credentials
===========

| ``/health`` と Swagger UI の閲覧を除き、すべてのアクセスに以下のシークレット情報が必要です。本ドキュメントでは値を伏字 (``********``) にしています。
| Except for ``/health`` and viewing the Swagger UI, every access requires the following secret information. The values are masked (``********``) in this document.

.. list-table::
    :header-rows: 1
    :widths: 1, 1, 3

    * - Name
      - Value
      - Used for
    * - ``API_KEY``
      - ``********``
      - | REST API (``/api/*``) の ``X-Api-Key`` ヘッダー
        | ``X-Api-Key`` header of the REST API (``/api/*``)
    * - ``WS_API_KEY``
      - ``********``
      - | WebSocket (``/ws``) の ``X-Api-Key`` ヘッダーまたはクエリ ``api_key``。``API_KEY`` とは別の値で、``API_KEY`` では接続できません。
        | ``X-Api-Key`` header or query ``api_key`` of the WebSocket (``/ws``). It is a different value from ``API_KEY``; ``API_KEY`` cannot connect.
    * - Web frontend login
      - ``********``
      - | リアルタイムモニタ画面・API テスト画面のユーザー名とパスワード
        | User name and password of the realtime monitor page and the API test page
    * - MQTT login
      - ``********``
      - | 端末が MQTT ブローカーへ接続するときのユーザー名とパスワード (フロントエンドでは使いません)
        | User name and password with which terminals connect to the MQTT broker (not used by frontends)

.. important::

    | これらの値は、URL サイト ``questar-net.dev`` の管理者へ問い合わせてください。
    | Ask the administrator of the URL site ``questar-net.dev`` for these values.

    | API キーを公開リポジトリや、誰でも取得できる Web ページのソースに書かないでください。ブラウザで動くフロントエンドからキーを使う場合は、リアルタイムモニタ画面と同じように、サーバー側 (リバースプロキシ) でキーを付けて中継する構成を検討してください。
    | Do not write the API keys in a public repository or in the source of a web page that anyone can download. When a frontend running in a browser needs a key, consider adding the key on the server side (a reverse proxy) as the realtime monitor page does.

.. _section-access-errors:

Authentication Errors
=====================

.. list-table::
    :header-rows: 1
    :widths: 2, 3

    * - Case
      - Response
    * - | REST API: ``X-Api-Key`` がない、または値が違う
        | REST API: no ``X-Api-Key``, or a wrong value
      - ``401 {"detail": "invalid or missing X-Api-Key"}``
    * - | REST API: サーバーに ``API_KEY`` が設定されていない
        | REST API: ``API_KEY`` is not set on the server
      - ``403 {"detail": "disabled: API_KEY is not set"}``
    * - | WebSocket: キーがない、値が違う、またはサーバーに ``WS_API_KEY`` が設定されていない
        | WebSocket: no key, a wrong value, or ``WS_API_KEY`` is not set on the server
      - | 接続を拒否 (HTTP ``403 Forbidden``)
        | The connection is refused (HTTP ``403 Forbidden``)
    * - | Web フロントエンド: ログインしていない、またはユーザー名・パスワードが違う
        | Web frontends: not logged in, or a wrong user name or password
      - ``401 Unauthorized``

.. _section-access-example:

Example
=======

.. code-block:: bash

    API_KEY='********'       # ask the administrator of questar-net.dev
    WS_API_KEY='********'

    curl https://questar-net.dev/health
    curl -H "X-Api-Key: $API_KEY" https://questar-net.dev/api/devices

    # WebSocket (e.g. websocat)
    websocat "wss://questar-net.dev/ws?api_key=$WS_API_KEY&device_id=skz00010"
