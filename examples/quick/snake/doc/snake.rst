Snake Example
=============

The Snake example is a small game with touch controls. The game logic is written
in Python and the user interface in QML.

Steer the snake with the arrow buttons on the screen, or with the arrow keys on
a desktop computer. The snake eats the food, grows, and gets faster. It passes
through the walls and comes out on the opposite side, but the game is over when
it runs into itself. If the snake fills the whole board, you win.

The ↻ button starts a new game, and the ❚❚ button pauses it. The space key
pauses and continues the game as well.

How it works
------------

The ``SnakeGame`` class in ``snakegame.py`` holds the whole game state: the
snake, the food, the score, and whether the game is paused or over. It is
registered as a QML type with ``@QmlElement``, so ``Main.qml`` can create it
and bind to its properties. A ``QTimer`` moves the snake one cell per step.

QML only draws this state and sends the chosen direction back by calling the
``turn()`` slot.

.. image:: snake.png
   :width: 300
   :alt: Snake Example Screenshot
