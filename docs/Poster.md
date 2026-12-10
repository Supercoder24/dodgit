# Instructions (from Canvas)

User → Experience → Toy Concept → Prototype → Testing → Learning

Over the course of this semester, you have worked through the Human-Centered Design process to identify users, define experiences, generate concepts, build prototypes, and test your ideas.

Your showcase poster should communicate the story of your project:

* Who is the user?
* What experience are you trying to create?
* What toy did you design?
* What did you prototype and test?
* What did you learn?
* What would you do next?

Remember: A strong poster explains how your design decisions were informed by users, testing, and iteration.

## Poster Requirements
Your poster must be no larger than: 44 inches wide × 34 inches tall

Design your poster so that someone can understand the key ideas within a few minutes of viewing it.

At a minimum, your poster should address the following:

* User
  * Who is the intended user?
  * What needs, motivations, or challenges influenced your design?
* Desired Experience
  * What experience were you trying to create?
  * What did you want users to feel, learn, discover, practice, or accomplish?
* Toy Concept
  * What is your toy?
  * How does it create the intended experience?
* Prototype
  * What prototype(s) did you build?
  * Include photographs, diagrams, sketches, screenshots, or other visuals.
* Testing and Feedback
  * How did you evaluate your design?
  * What observations, feedback, or insights did you gather?
  * What You Learned
  * What assumptions were confirmed?
  * What assumptions were challenged?
  * How did the testing influence your design?
* Next Steps
  * If you continued developing this project, what would you do next?
 

## Design Recommendations
A strong poster:

* Uses visuals more than text.
* Has a clear title and organization.
* Includes photos of prototypes and testing.
* Focuses on users and experiences, not just technical details.
* Is understandable to someone outside of engineering.
* Ask yourself: Could a parent, teacher, museum visitor, or toy company representative understand my project from this poster?

# Layout and Design
Header
* Cross section picture of dodgeball (dodgeball.png)
* Team name and tagline ("Dodgit: a Fair Dodgeball")
* Team member names
  * Felix Airhart (foa20)
  * Spencer Davis (jsd350)
  * Samuel Higgins (sch515)
  * Abhishek Humagain (ah3961)

3 Columns
1. User, Experience, Toy Concept
2. Prototyping and Images
3. Testing (Graph), Feedback, Learning, and Next Steps

Footer
* Mississippi State University Logo and Name (logo.png)
* Class Code and Name (ECE 4990/6990: Human Centered Embedded Systems Design)
* Year (Fall 2026)

Header and footer:
* Maroon background (University standard: #5D1725)
* White text

Each section:
* Light gray background (University standard: #C1C6C8)
* Black text
* Dark gray border (University standard: #777777)

Overall:
* White background

# Content

## User
A 10-year-old boy who loves throwing things and playing outside with friends. He is active, able to run, throw, catch and dodge, and doesn't mind getting hit by a ball if it doesn't hurt. He has small hands, wants the toy to react when something happens, and gets frustrated by cheating and arguments over rules ("I got you!" / "No you didn't!").

## Experience
A fast, competitive throwing game with friends that:
* feels satisfying when you hit someone;
* feels exhilarating when you dodge a throw;
* is fair, so nobody argues over the rules;
* needs no setup;
* play with as many friends as show up.

## Toy Concept
Dodgit is a dodgeball that referees itself. Each player wears a pouch; the ball knows who is holding it, notices when it is thrown, and figures out which player it hit. It uses an Ultra-Wideband (UWB) radio (a Qorvo DWM3001CDK board in the ball and in every pouch) to measure the distance to each player, and an accelerometer to detect the throw and the impact. Each hit costs the player one of their three lives, and their pouch lights show it.

## Prototyping
Initial testing was performed with only two UWB radio boards, to confirm accelerometer and radio effectiveness, which determined the project's feasibility.

After feasibility was confirmed, we prototyped with 1 ball and 4 pouches, with various peripherals connected such as an external reset button on the ball and speakers and multicolor LED light strips on the pouches. We mounted the ball electronics and a battery inside a 3D-printed housing in a foam dodgeball. We mounted the pouch electronics and batteries and peripherals inside 3D-printed housings in phone-sized fanny packs that the players can wear.

## Images
* CAD renderings of ball and pouch casings
* Pictures of ball and pouch internals
* FSM render (fsm.png)
Caption: Ball main state machine. Rounded boxes are states. Diamonds are functions that range once and decide the next state.

## Testing
Configured a Bluetooth link from the ball so that accelerometer and ranging data could be logged to a nearby laptop for finetuning the algorithm.

Initial tests were performed with just two boards and no casings or peripherals, which validated that the sensors were accurate enough.

Later tests involved installing the board and battery inside the ball, throwing the ball around some, and then analyzing the data to adjust the algorithm. Some of these tests were performed at short distances in the lab, and many others were conducted in a mid-sized field outside.

Recorded accelerometer data and analysis from one hit: `plots/accel_peak_annotated.png`

## Feedback/Learning
There were a few major challenges encountered in testing:
1. The accelerometer sometimes reboots on a really hard impact
2. A spinning ball reads a > 1g acceleration the whole time and never seems to enter "freefall"
3. Ranging does not work under a certain distance, such as when the ball hits a player's pouch directly
4. Dozens of edge cases occur in real gameplay, such as catching the ball, bouncing, holding the ball still for a long period of time, turning a player's pouch off and back on again, etc.

## Next Steps
1. Test with real users

There must be dozens more edge cases only discoverable by 10-year old kids, but not college students in a limited timeframe.

2. Make the devices more durable

Temporary solder joints and 3D printed housings would not stand up to rigorous use by young children.

3. Design a custom PCB (maybe combine with durability)

Fixes GPIO constraints and optimizes power usage by integrating UWB radio, accelerometer, LED strip drivers, battery power management, reset buttons, and the processor itself onto a single board.

# Other Notes
All images in `img/` folder (tracked with git-lfs).

Goal: Editable .pptx file