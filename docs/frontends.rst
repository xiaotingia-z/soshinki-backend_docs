.. _chapter-frontends:

=============
Web Frontends
=============

| soshinki-backend は以下の 2 つの Web フロントエンドを配信しています。
| soshinki-backend serves the following two web frontends.

.. important::

    | どちらもユーザー名とパスワードによるログイン (Basic 認証) が必要です。ログイン情報は、URL サイト ``questar-net.dev`` の管理者へ問い合わせてください。
    | Both require a login with a user name and a password (Basic authentication). Ask the administrator of the URL site ``questar-net.dev`` for the login information.

    | API キーはサーバー側で付けて中継するため、これらの画面で API キーを入力する必要はありません。
    | The API keys are added on the server side when relaying, so you do not need to enter them on these pages.

.. _section-frontends-monitor:

Realtime Monitor
================

*URL*

``https://questar-net.dev/monitor/?device_id=<device_id>``

| 例 / Example: ``https://questar-net.dev/monitor/?device_id=skz00010``

| ``<device_id>`` には表示する端末の ID (英小文字・数字) を指定します。
| Give the ID of the terminal to show (lowercase letters and digits) as ``<device_id>``.

*Screenshots*

.. figure:: ./img/monitor_dark.png
    :width: 100%

    ``?device_id=skz00010``

.. figure:: ./img/monitor_light.png
    :width: 100%

    ``?device_id=skz00010&theme=light``

.. _section-frontends-apitest:

API Test Page
=============

*URL*

``https://questar-net.dev/apitest/``

*Screenshots*

.. figure:: ./img/apitest_devices.png
    :width: 100%

    GET /api/devices

.. figure:: ./img/apitest_aggregate.png
    :width: 100%

    GET aggregate

.. figure:: ./img/apitest_ws.png
    :width: 100%

    WS /ws
