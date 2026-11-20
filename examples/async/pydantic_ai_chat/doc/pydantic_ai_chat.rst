Async "Pydantic AI Chat" Example
================================

A chat window in Qt Quick whose answers stream in word by word. The backend is
an agent of `Pydantic AI <https://ai.pydantic.dev>`_. It runs in the event
loop of ``QtAsyncio``, next to the Qt event loop, so no thread is needed.

The example needs no network and no API key. The agent uses a ``FunctionModel``,
a model of Pydantic AI that runs a Python function instead of a language model.
The function streams a canned reply word by word, the same way a real model
streams its answer.

The example consists of three parts:

* ``agent.py`` creates the agent. It does not import anything from Qt.
* ``chatmodel.py`` exposes the conversation to QML as a ``QAbstractListModel``.
  A coroutine reads the streamed text of the agent and appends each piece to
  the last message of the model.
* ``main.qml`` shows the messages in a ``ListView``. The button sends the text
  and turns into a *Cancel* button while an answer is streaming.

The example also shows:

* ``stream_text(delta=True, debounce_by=None)`` delivers every piece of text as
  soon as it arrives. With the default setting Pydantic AI groups the pieces
  that arrive within 0.1 seconds, and the text would appear in large steps.
* ``message_history`` passes the earlier messages to the next run, so the agent
  knows the whole conversation.
* Cancelling the ``asyncio`` task stops the stream and keeps the part of the
  answer that has already arrived.

To run the example, install the requirements and start ``main.py``:

.. code-block:: bash

    pip install -r requirements.txt
    python main.py

.. note:: Providers that talk to a server need network I/O in the event loop.
          ``QtAsyncio`` does not implement socket-based networking yet, so use
          a ``FunctionModel`` or a ``TestModel`` of Pydantic AI in this example.
