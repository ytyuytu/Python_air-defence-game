# Air-defence-simulator

An interactive 2D air defense simulator written in Python with Pygame. The player controls an anti-aircraft gun and defends a protected object from incoming rockets, either manually or in an automatic mode driven by radar data.

## Overview

Rockets spawn at random points above the screen and fly toward the protected object. Both rockets and bullets are affected by gravity and air resistance, so projectiles follow ballistic trajectories. The goal is to destroy incoming rockets before they reach the object. The object has 3 HP, and each rocket hit removes 1 HP. When HP reaches zero, the game ends.

## Features

- Ballistic physics for bullets and rockets (gravity and air resistance)
- Manual gun control with rotation and rate-limited fire
- Automatic mode that uses radar detections to aim and fire
- Rotating radar with a limited detection range and a compact display
- Protected object with a health counter
- Randomized rocket spawn positions and speeds

## Controls

- Left / Right arrow: rotate the gun (disables automatic mode)
- Space: fire (disables automatic mode)
- A: enable automatic mode

## Installation

Requires Python 3.x.

    git clone https://github.com/<your-username>/<repo-name>.git
    cd <repo-name>
    pip install pygame
    python pvo_simulator_final.py

## Gameplay Rules

1. A new rocket appears roughly every 1.5 seconds and heads toward the protected object.
2. The gun can fire once every 0.5 seconds.
3. Each rocket that reaches the object reduces its HP by 1.
4. At 0 HP the message «Объект уничтожен!» is shown and the program exits.

## Code Structure

- MovingObject: base class holding position, velocity, and the physics update
- Bullet: projectile fired by the gun
- Rocket: incoming target aimed at the protected object
- Gun: rotation and firing logic with a cooldown
- ProtectedObject: the object being defended, with HP
- Radar: rotating sensor that detects targets within range

## Configuration

- Window size: 1200x800
- Frame rate: 60 FPS
- Gravity: 0.3
- Air resistance factor: 0.99
- Radar range: 800 px, rotation speed 90 degrees per second
- Gun cooldown: 0.5 s
- Protected object HP: 3

## Known Limitations

- In automatic mode the aiming logic compares the target angle against a fixed upward direction rather than the gun’s current angle, so aiming is not accurate.
- The radar also tracks the gun’s own bullets as targets.
- There is no scoring, restart, or pause functionality.

## Possible Improvements

- Lead-target aiming that accounts for ballistics
- Score and difficulty progression
- Sound and explosion effects
- Multiple guns and different target types
- Menu, pause, and restart options


