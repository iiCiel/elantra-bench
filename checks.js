// Routine checks: what to look at, how, what is right, what is wrong, and what to do about it.
// c(id, routine, title, minutes, { ids: parts that glow, open: 'hood'|'trunk'|'doors', ghost: 1 see-through body }, why, how[], good[], bad[])
//   bad: [level, 'what you see', 'what it means', 'do this | then this', { f: [part, version, fault], g: diagnosis, j: job }]
//   level: ok = no rush, soon = this week, stop = do not drive
// Frequencies follow the Owner Maintenance Schedule in the 2018 Elantra owner's manual (chapter 7). No torque values on purpose.
export const ROUTINES = [
  { id: 'fuel', n: 'Every fill-up', days: 14, sub: 'While the pump runs, or once every two weeks' },
  { id: 'month', n: 'Once a month', days: 30, sub: 'Parked at home, tires cold' },
  { id: 'season', n: 'Spring and fall', days: 182, sub: 'Before the heat, and before the salt' },
  { id: 'year', n: 'Once a year', days: 365, sub: 'Pick a month and keep it' },
  { id: 'drive', n: 'Every drive', days: 0, sub: 'Nothing to open. Just notice.' },
];
export const CHECKS = [];
const c = (id, r, t, m, v, why, how, good, bad) => CHECKS.push({ id, r, t, m, ...v, why, how, good, bad: bad.map(([l, s, w, d, k = {}]) => ({ l, s, w, d: d.split(' | '), ...k })) });

/* ── every fill-up ── */
c('oil', 'fuel', 'Engine oil level', 3, { ids: ['dipstick'], open: 'hood' }, 'Running low on oil is what kills this engine. Nothing else on this list matters as much.',
  ['Park on level ground. Engine warm, then off for about 5 minutes.', 'Pull the yellow dipstick, wipe it clean, push it all the way back in.', 'Pull it again and read the wet line at the tip.'],
  ['The line sits between the low and full marks', 'Oil is honey to brown and feels slick'],
  [['soon', 'The line is at or under the low mark', 'The engine is using oil or leaking it.', 'Add a little 5W-20 through the fill cap, wait a minute, read it again. | Stop at the full mark. Never go over. | Write down the date and miles. | Look under the car for drips. | Read it again next fill-up. If it keeps dropping, ask a dealer for an oil consumption test.', { f: ['pistons', 0, 0], g: 'oiluse' }],
    ['stop', 'No oil on the stick, or the red oil light is on', 'The bearings are running dry. Minutes of driving can ruin the engine.', 'Do not start it. | Add oil until it reads on the stick, and look for where it went. | Start it. If the red light does not go out in a few seconds, shut it off and tow it.', { f: ['rods', 0, 0], g: 'oilLight' }],
    ['stop', 'Milky, like coffee with cream', 'Water or coolant is in the oil. The head gasket is the main suspect.', 'Do not drive it. | Check the coolant level with the engine cold. | Tow it for a cooling system pressure test. | Only a little foam under the cap after lots of short cold trips can be plain moisture: change the oil and watch it.', { f: ['head', 0, 0], g: 'smokeWhite' }],
    ['soon', 'The line is above the full mark', 'Too much oil. The crank can whip it into foam.', 'Drain or pump a little out until it reads under full. | Wipe the stick and read it twice.', { j: 'oil' }],
    ['soon', 'Black, gritty, or it smells like gas', 'The oil is worn out.', 'Change the oil and filter now. Do not wait for the mileage.', { j: 'oil' }]]);
c('coolantLook', 'fuel', 'Coolant level', 1, { ids: ['reservoir'], open: 'hood' }, 'Low coolant means overheating, and one bad overheat can warp the head.',
  ['Engine cold. Never open the cap hot: it sprays boiling coolant.', 'Look at the side of the plastic tank. You do not need to open anything.'],
  ['The level is between L and F', 'It looks clean, with no sludge or oil on top'],
  [['soon', 'Below the L line', 'A small leak, or it has not been topped up in years.', 'Engine cold: open the cap slowly and fill to between L and F with 50/50 coolant that is safe for aluminum. | Write down the level. | Look again in a week. If it dropped, it is leaking.', { f: ['reservoir', 0, 0], g: 'leakGreen' }],
    ['stop', 'Empty, or it keeps going down', 'There is a real leak. It can overheat on the next drive.', 'Do not drive far. Watch the temperature gauge. | Look for wet or crusty spots at the hoses, radiator and water pump. | No outside leak and white sweet smoke: suspect the head gasket. Tow it.', { f: ['waterpump', 0, 0], g: 'hot' }],
    ['soon', 'Rusty brown, or an oily film', 'Old coolant is eating the system, or oil is getting in.', 'Rusty: have it flushed and refilled. | Oily: do not drive it. Have the head gasket checked.', { f: ['head', 0, 0] }]]);
c('washerLook', 'fuel', 'Washer fluid', 1, { ids: ['washer'], open: 'hood' }, 'Salt spray on a dry windshield blinds you in seconds.',
  ['Open the blue cap with the windshield picture on it and look in.', 'Pull the wiper stalk once and watch the spray.'], ['Fluid is easy to see near the top', 'Both sides spray and reach the glass'],
  [['ok', 'Low or empty', 'Just used up.', 'Fill it. From October to April use winter fluid rated for well below zero. | Do not use plain water: it freezes and cracks the tank.'],
    ['soon', 'Tank is full but nothing sprays', 'Frozen, blocked nozzle, or a dead pump.', 'Warm the car up and try again. | Clear each nozzle with a pin. | Listen for a hum when you pull the stalk. No hum: check the fuse, then the pump.', { f: ['washer', 0, 0] }],
    ['ok', 'Level drops fast and the ground is wet', 'The tank or a hose is cracked.', 'Fill it and look under the front passenger corner for the drip. | Replace the cracked piece.', { f: ['washer', 0, 0] }]]);
c('tireLook', 'fuel', 'Walk around the tires', 1, { ids: ['wheelsF', 'wheelsR'] }, 'You can see most flats coming days before they happen.',
  ['Walk once around the car.', 'Look at how each tire sits, then at the sidewall and the tread.'], ['All four sit at the same height', 'Sidewalls are smooth, nothing stuck in the tread'],
  [['soon', 'One tire looks lower than the others', 'It is losing air.', 'Fill it to the number on the driver door sticker. | Check it again tomorrow. | Dropped again: a shop can find and patch the leak.', { f: ['wheelsR', 0, 1], g: 'tpms' }],
    ['stop', 'A bulge or bubble on the sidewall', 'The cords inside are broken. It can burst without warning.', 'Do not drive on it. Put the spare on. | Replace that tire. A bulge cannot be repaired.', { f: ['wheelsF', 0, 0], g: 'bulge' }],
    ['soon', 'A nail or screw in the tread', 'It may still be holding air.', 'Leave it in. Pulling it out lets the air go. | Check the pressure and drive gently to a tire shop. | In the tread it can usually be patched. In the sidewall it needs a new tire.'],
    ['stop', 'Deep cracks, or threads showing', 'The tire is finished.', 'Do not drive on it. Use the spare and replace the tire.', { f: ['wheelsF', 0, 0] }]]);
c('drips', 'fuel', 'Spots on the ground', 1, { ids: ['oilpan', 'radiator', 'trans'], ghost: 1 }, 'The color tells you what is leaking.',
  ['Look at the spot where the car sat overnight.', 'Not sure? Slide clean cardboard under the engine tonight and look at it in the morning.'], ['Dry ground', 'Clear water under the passenger side after using the A/C. That is normal.'],
  [['soon', 'Brown or black', 'Engine oil.', 'Check the oil level right away. | Look at the drain plug and filter first, then up at the valve cover. | A few drops a week: keep the level up and book it. A puddle: do not drive.', { f: ['oilpan', 0, 0], g: 'leak' }],
    ['soon', 'Green, orange or pink, smells sweet', 'Coolant. It is poisonous to pets, so wipe it up.', 'Check the tank with the engine cold and top it up. | Find the wet hose, clamp or pump before a long drive.', { f: ['hoses', 0, 0], g: 'leakGreen' }],
    ['soon', 'Red or dark red, thin', 'Transmission fluid.', 'Book it this week. | There is no dipstick to check it with, so do not wait until it slips.', { f: ['trans', 0, 0], g: 'leakRed' }],
    ['stop', 'Clear and slippery, near a wheel', 'Brake fluid. You could lose your brakes.', 'Press the pedal. Soft or sinking means do not move the car. | Tow it to a shop.', { f: ['fuelLines', 0, 0], g: 'leakBrake' }],
    ['stop', 'Rainbow shine and a gas smell', 'Fuel. It can catch fire.', 'Do not start it. No smoking, no sparks. | Move away and call for a tow.', { f: ['fuelLines', 0, 0], g: 'fuelsmell' }]]);

/* ── once a month ── */
c('pressure', 'month', 'Tire pressure', 5, { ids: ['wheelsF', 'wheelsR'] }, 'The dash light only comes on when a tire is already very low.',
  ['Do it cold: parked at least 3 hours.', 'Read the number on the sticker in the driver door frame. Not the number on the tire.', 'Check all four with a gauge, and the spare too.', 'Fill or let out air until they match the sticker.'], ['All four match the sticker', 'They are close to what you read last month'],
  [['ok', 'All four are a few psi low', 'Cold weather does this. About 1 psi for every 10 °F.', 'Fill all four to the sticker. | Check again after the next big cold snap.', { g: 'tpms' }],
    ['soon', 'The same tire is low again', 'A slow leak: nail, valve, or a rusty rim edge.', 'Fill it. | Spray soapy water on the tread, valve and rim edge. Bubbles show the leak. | Have it patched, or a new valve fitted.', { f: ['wheelsR', 0, 1] }],
    ['soon', 'The tire light blinks for a minute, then stays on', 'The system has a fault. Usually a dead sensor battery.', 'Check the pressures by hand anyway. | Have a shop read which sensor is dead.', { f: ['wheelsR', 0, 1], g: 'tpms' }]]);
c('tread', 'month', 'Tire tread', 4, { ids: ['wheelsF', 'wheelsR'] }, 'Tread moves water and slush out of the way. Uneven tread also tells you what else is worn.',
  ['Push a quarter into a groove, Washington\'s head first. Then a penny, Lincoln\'s head first.', 'Test the outside edge, the middle and the inside edge.', 'Slide your hand across the tread both ways.'], ['The tread covers part of Washington\'s head', 'It feels even and smooth across the whole tire'],
  [['ok', 'You can see the top of Washington\'s head', 'About 4/32 of an inch left. Weak in rain and snow.', 'Start shopping for tires. | Get them on before winter, not after.'],
    ['stop', 'You can see all of Lincoln\'s head', 'Under 2/32 of an inch. The tire is worn out.', 'Replace them now. | Buy at least two of the same, and have the better pair put on the back.', { f: ['wheelsF', 0, 0] }],
    ['soon', 'Both edges are worn', 'It ran with too little air.', 'Set the pressure to the sticker and check it every month.', { g: 'wearEdges' }],
    ['soon', 'Only the middle is worn', 'It ran with too much air.', 'Set the pressure to the sticker.', { g: 'wearCenter' }],
    ['soon', 'One edge is worn', 'The alignment is off, or a front-end joint is loose.', 'Have the joints checked first, then get an alignment.', { f: ['controlArms', 0, 0], g: 'wearInner' }],
    ['soon', 'High and low spots, like scoops', 'Tired shocks, or the tires were never rotated.', 'Have the shocks checked. | Rotate the tires.', { f: ['wheelsR', 0, 0], g: 'cupping', j: 'rotate' }]]);
c('lugs', 'month', 'Lug nuts', 3, { ids: ['wheelsF', 'wheelsR'] }, 'It takes three minutes. A loose wheel comes off.',
  ['Count five nuts on every wheel.', 'With the car on the ground, push each one with the lug wrench. It should not turn.'], ['Five on each wheel', 'None of them move'],
  [['stop', 'One turns easily', 'The wheel is coming loose.', 'Snug all five in a star pattern by hand. | Finish with a torque wrench at the spec in the owner\'s manual. | Check again after 50 miles.'],
    ['stop', 'One is missing or the stud is broken', 'The others are carrying its load.', 'Do not drive on the highway. | Replace the stud and nut before you use the car again.'],
    ['soon', 'Rust streaks running out from a nut', 'That nut has been moving.', 'Take the wheel off and look at the holes. Stretched holes mean a new wheel. | Clean the faces, refit and torque it.', { f: ['wheelsF', 0, 1] }]]);
c('lamps', 'month', 'All the lights', 3, { ids: ['lights'] }, 'You never see your own brake lights go out.',
  ['Turn on the headlights and the hazards. Walk around the car.', 'Back up to a wall or a window at night and press the brake. Or film it with your phone.', 'Try low beam, high beam, reverse and the plate light.'], ['Every light works, same color and brightness left and right', 'Lenses are clear and dry inside'],
  [['soon', 'One light is out', 'A bulb, or a bad contact.', 'Swap in the bulb type listed in the owner\'s manual. | Still dark: look for a green or burned socket.', { f: ['lights', 0, 0] }],
    ['stop', 'No brake lights at all', 'The switch at the pedal, or a fuse. Cars behind you cannot tell that you are stopping.', 'Do not drive in traffic. | Check the fuse first, then the switch on the brake pedal.', { f: ['fusebox', 0, 0] }],
    ['soon', 'A turn signal clicks twice as fast', 'One bulb on that side is dead.', 'Walk around, find the dark one and replace it.'],
    ['ok', 'The headlight is yellow or cloudy', 'The sun cooked the plastic.', 'Polish it with a headlight kit. | Seal it after, or it comes back in months.', { f: ['lights', 0, 0] }],
    ['soon', 'Water inside a lamp', 'The seal or the lens is cracked.', 'Dry it out and seal the crack. | A puddle inside kills the board: replace the lamp.', { f: ['lights', 1, 0] }]]);
c('brakeLook', 'month', 'Brakes through the wheels', 4, { ids: ['brakesF', 'brakesR'], ghost: 1 }, 'Pads are cheap. Rotors and calipers are not.',
  ['Shine a flashlight between the spokes.', 'Find the pad: the block pressed against the shiny disc.', 'Look at the pad thickness and at the face of the disc.'], ['The pad lining is thicker than two stacked pennies', 'The disc is smooth and shiny. Orange rust after rain is normal and goes away in a few stops.'],
  [['soon', 'The lining is about two pennies thick or less', 'The pads are almost done.', 'Replace the pads on both sides of that axle. | Look at the discs while you are there.', { f: ['brakesF', 0, 0], j: 'brakes' }],
    ['soon', 'Deep grooves or a tall lip on the disc', 'The disc is worn.', 'Replace the discs together with the pads, both sides.', { f: ['brakesF', 0, 0], j: 'brakes' }],
    ['soon', 'One pad is much thinner than the other', 'The caliper is sticking.', 'Clean and grease the slide pins, or replace the caliper. | Feel for a hot wheel after a drive.', { f: ['brakesF', 0, 1], g: 'brakepull' }],
    ['stop', 'Metal on metal, or a grinding sound', 'The lining is gone.', 'Do not drive it. | Tow it, or do the pads and discs where it sits.', { f: ['brakesR', 0, 0], g: 'brakeGrind', j: 'rearbrakes' }]]);
c('batteryLook', 'month', 'Battery', 2, { ids: ['battery'], open: 'hood' }, 'Ohio cold finds weak batteries.',
  ['Look at both terminals and the case.', 'Try to twist each clamp by hand.', 'Think back: did it crank fast this week?'], ['Clean, dry metal at both posts', 'Clamps do not move and the case is flat'],
  [['soon', 'White, blue or green crust', 'Acid is eating the connection.', 'Key off. Take off the black cable first, then the red. | Brush with baking soda and water, rinse, dry. | Red back on first, black last.', { f: ['battery', 0, 0], j: 'battery' }],
    ['stop', 'Swollen, cracked or leaking case', 'It can vent gas and acid.', 'Do not charge or jump it. | Wear gloves and glasses, and replace it.', { f: ['battery', 0, 0], j: 'battery' }],
    ['soon', 'Slow, lazy cranking', 'The battery is getting weak, or a cable is.', 'Get it load tested. Most parts stores do it free. | Replace it before winter if it fails.', { g: 'nocrank', j: 'battery' }]]);

/* ── spring and fall ── */
c('beltLook', 'season', 'Drive belt', 4, { ids: ['belt', 'tensioner'], open: 'hood' }, 'One belt runs the alternator, water pump and A/C. If it breaks, the engine overheats.',
  ['Engine off, key out. Look down at the passenger end of the engine with a flashlight.', 'Look at the ribs and both edges.', 'Then start it, hands and sleeves away, and just listen.'], ['Black, even ribs and clean edges', 'Runs straight and quiet'],
  [['soon', 'Cracks, missing chunks or a frayed edge', 'The belt is at the end.', 'Replace the belt. | Spin the tensioner and idler by hand while it is off. They should be silent.', { f: ['belt', 0, 0], j: 'belt' }],
    ['soon', 'Shiny ribs, or a squeal on cold starts', 'It is slipping.', 'Replace the belt. | Still squeals: the tensioner is weak.', { f: ['tensioner', 0, 0], g: 'squeal', j: 'belt' }],
    ['soon', 'Wet with oil or coolant', 'Something above it leaks.', 'Find the leak first: water pump, valve cover or timing cover. | Then fit a new belt. A soaked belt does not recover.', { f: ['waterpump', 0, 0], j: 'belt' }]]);
c('hoseLook', 'season', 'Hoses', 4, { ids: ['hoses', 'reservoir'], open: 'hood' }, 'A hose that bursts on the highway dumps all the coolant at once.',
  ['Engine fully cold.', 'Squeeze the big upper and lower radiator hoses.', 'Look at both ends, where the clamps are.'], ['Firm but springy, like a new garden hose', 'Dry and clean at the clamps'],
  [['soon', 'Soft, mushy or swollen', 'The rubber is breaking down from inside.', 'Replace that hose and its clamps. | Do both big hoses at once and use fresh coolant.', { f: ['hoses', 0, 0] }],
    ['soon', 'Crusty white, green or orange at the end', 'It has been leaking and drying there.', 'Replace the clamp and look at the hose end. | Top up and watch the level for a week.', { f: ['hoses', 1, 0], g: 'smellSweet' }],
    ['soon', 'Hard and cracked', 'Old rubber.', 'Replace it before summer or winter, not in the middle of it.', { f: ['hoses', 0, 0] }]]);
c('wipers', 'season', 'Wipers', 3, { ids: ['glass'] }, 'Blades last 6 to 12 months. You find out in the first storm.',
  ['Lift each arm gently. Do not let it snap back on the glass.', 'Wipe the rubber with a damp cloth and look at the edge.', 'Lower them, spray washer fluid and watch one full wipe.'], ['The rubber edge is straight and soft', 'The glass is clear after one pass'],
  [['ok', 'Streaks or lines', 'Dirty or worn rubber.', 'Clean the rubber and the glass. | Still streaks: new blades.'],
    ['ok', 'It skips and chatters', 'The rubber is stiff, or there is wax on the glass.', 'Clean the glass with alcohol. | Still chatters: new blades.'],
    ['soon', 'Torn rubber, or metal touching the glass', 'It will scratch the windshield.', 'Do not use them. Fit new blades today.'],
    ['soon', 'A chip or crack in the glass', 'Cold and bumps make it grow.', 'Get a chip filled this week, while it is small. | A long crack means a new windshield.', { f: ['glass', 0, 0] }]]);
c('airLook', 'season', 'Engine air filter', 5, { ids: ['airbox', 'airfilter'], open: 'hood' }, 'Hyundai says look every 7,500 miles and replace at 22,500.',
  ['Open the clips on the black air box, driver side.', 'Lift the filter out and hold it up to the light.', 'Wipe the box out before you put it back.'], ['Light comes through the paper', 'Light gray at most, dry, and the rubber edge is whole'],
  [['ok', 'Dark, no light comes through', 'It is full.', 'Fit a new one, same way up.', { f: ['airfilter', 0, 0], j: 'air' }],
    ['ok', 'Leaves, seeds or a nest', 'A mouse or a lot of road dirt.', 'Vacuum the box. New filter. | Look for chewed wires nearby.', { f: ['harness', 0, 0], j: 'air' }],
    ['soon', 'Oily or soaked', 'Oil is coming back through the breather, or water got in.', 'New filter. | Oily: have the PCV valve checked. | Wet: did you drive through deep water? Check the oil for milkiness.', { f: ['pcv', 0, 0], j: 'air' }]]);
c('cabinLook', 'season', 'Cabin filter', 5, { ids: ['cabinFilter'], ghost: 1 }, 'It is the air you breathe, and a clogged one strains the fan motor.',
  ['Empty the glove box and drop it down.', 'Pull the filter tray out from behind it.'], ['Light gray, dry, no smell'],
  [['ok', 'Dark, or full of leaves', 'Clogged.', 'Fit a new one. The airflow arrow must match the old one.', { f: ['cabinFilter', 0, 0], j: 'cabin' }],
    ['ok', 'Damp or smells musty', 'Moisture and mold.', 'New filter. | Run the fan on high with the A/C off for 5 minutes. | Smell stays: the evaporator needs cleaning.', { g: 'smellMusty', j: 'cabin' }]]);
c('exhaustLook', 'season', 'Exhaust', 5, { ids: ['centerMuffler', 'exhaustPipe', 'heatshield'], ghost: 1 }, 'A leak under the cabin can let carbon monoxide in. You cannot smell that.',
  ['Engine cold. Crouch at the side and the back with a flashlight. Do not crawl under a car on a jack.', 'Follow the pipe from the middle to the back.', 'Then start it outside and listen for puffing.'], ['Brown surface rust is fine', 'The pipe hangs level and the sound is smooth'],
  [['stop', 'Puffing sound, or black soot around a joint', 'Exhaust is leaking. Under the cabin that is dangerous.', 'Windows down, short trip only, straight to a shop. | Headache or dizziness: get out into fresh air.', { f: ['centerMuffler', 0, 0], g: 'centerLeak' }],
    ['soon', 'Holes or thick flaking rust', 'It is rusting through.', 'Replace the rusted section with new clamps and hangers.', { f: ['exhaustPipe', 0, 0], g: 'exloud' }],
    ['soon', 'Something hangs low or swings', 'A rubber hanger or a clamp broke.', 'Fit a new hanger. | Until then do not drive over anything tall.', { g: 'scrape' }],
    ['ok', 'A tinny buzz', 'A loose heat shield.', 'Tighten or clamp the shield. Do not just rip it off.', { f: ['heatshield', 0, 0], g: 'shieldBuzz' }]]);
c('rust', 'season', 'Rust and salt underneath', 10, { ids: ['subframe', 'fuelLines', 'body'], ghost: 1 }, 'Road salt ends more Ohio cars than miles do.',
  ['Rinse the underside: a car wash with underbody spray, or a hose. In winter do it every couple of weeks.', 'When it is dry, look along the sills, wheel arches, brake lines and the front frame.', 'Push a screwdriver handle against anything flaky.'], ['Light surface rust on thick steel', 'Metal feels solid and the thin lines are dry'],
  [['ok', 'Paint chips or small bubbles', 'Rust is starting under the paint.', 'Sand to clean metal, prime, paint. An hour now saves a panel later.', { f: ['body', 0, 0] }],
    ['stop', 'Thin brake or fuel lines are flaking or wet', 'They can burst when you brake hard.', 'Do not drive it if anything is wet. | Have the line replaced, not patched.', { f: ['fuelLines', 0, 0], g: 'leakBrake' }],
    ['stop', 'A hole, or soft metal in the frame', 'The suspension bolts to that.', 'Have a shop look before you drive on the highway.', { f: ['subframe', 0, 0] }]]);
c('boots', 'season', 'Rubber boots at the front wheels', 5, { ids: ['axles', 'tieRods', 'controlArms'], ghost: 1 }, 'A torn boot costs little. The joint it protects costs a lot.',
  ['Turn the wheel fully to one side. Look behind the tire with a flashlight.', 'Find the ribbed rubber boot on the axle, and the small round ones on the joints.', 'Do the other side.'], ['All boots are whole and dry'],
  [['soon', 'Grease flung around inside the wheel', 'The axle boot is torn.', 'Caught early, a new boot and grease can be enough. | Clicking in tight turns means the axle needs replacing.', { f: ['axles', 0, 0], g: 'cv' }],
    ['soon', 'A small joint boot is split', 'Dirt and water are getting into that joint.', 'Have the joint checked for play. | Replace it, then align the wheels.', { f: ['tieRods', 0, 0], g: 'steerKnock' }],
    ['stop', 'The wheel moves when you rock it', 'A joint or wheel bearing is loose.', 'Do not drive it until it is fixed.', { f: ['bearings', 0, 0], g: 'wander' }]]);
c('shocks', 'season', 'Shocks and springs', 4, { ids: ['struts', 'torsionBeam'], ghost: 1 }, 'Worn shocks eat tires and add stopping distance.',
  ['Push down hard on each corner and let go. Count the bounces.', 'Look at the strut behind each front wheel and the shock at the back.', 'Stand back: is the car level?'], ['It comes up once and stops', 'The tubes are dry and the car sits level'],
  [['soon', 'Wet, oily tube', 'The seal is gone and the oil is out.', 'Replace struts or shocks in pairs. | Get an alignment after front struts.', { f: ['struts', 0, 0], g: 'bouncy' }],
    ['soon', 'It keeps bouncing', 'Worn out.', 'Replace them in pairs.', { f: ['torsionBeam', 0, 0], g: 'bouncy' }],
    ['stop', 'One corner sits lower, or a coil is broken', 'A broken spring can cut the tire.', 'Do not drive it. | Replace the springs in pairs.', { f: ['struts', 0, 1], g: 'clunk' }]]);
c('belts', 'season', 'Seat belts', 3, { ids: ['seats'], open: 'doors' }, 'The one part you hope you never test.',
  ['Pull each belt all the way out and look at both sides.', 'Let it go. Click it in and tug.', 'Yank it fast: it should lock.'], ['Smooth edges, clicks in, rolls back by itself', 'Locks when you yank it'],
  [['stop', 'Cut, frayed or melted', 'It can tear in a crash.', 'Do not use that seat. | Replace the whole belt at a dealer.'],
    ['ok', 'Rolls back slowly', 'The webbing is dirty.', 'Pull it out, clean it with mild soap, let it dry fully before it rolls back.'],
    ['stop', 'It does not lock or the buckle lets go', 'It will not hold you.', 'Do not use that seat. Have it replaced.']]);

/* ── once a year ── */
c('hinges', 'year', 'Doors, hinges, locks and seals', 15, { ids: ['doors', 'hood', 'trunk'], open: 'doors' }, 'Ten minutes with a spray can saves hinges, latches and door bottoms.',
  ['Wipe each hinge and latch, then a little white lithium grease.', 'Rub silicone on the rubber seals so they do not freeze to the car.', 'Find the small slots along the bottom of each door. Poke them clear with a zip tie.'], ['Doors swing quietly and close with one push', 'The slots are open and the seals are soft'],
  [['soon', 'Water sloshes inside a door', 'The drain slots are blocked. The door rusts from inside.', 'Open the slots with a zip tie and let it drain. | Dry it and spray cavity wax inside.', { f: ['doors', 0, 1] }],
    ['ok', 'Torn or flat seal', 'Wind noise and leaks.', 'Glue a small tear with weatherstrip adhesive. | Replace a flat one.'],
    ['ok', 'You have to lift the door to close it', 'Worn hinge pins.', 'Have the hinges rebuilt or replaced before the latch wears too.', { f: ['doors', 0, 1] }]]);
c('brakeFluid', 'year', 'Brake fluid', 2, { ids: ['brakefluid'], open: 'hood' }, 'It soaks up water over the years, and then it boils on a long hill.',
  ['Wipe the top of the small tank by the firewall, driver side.', 'Read the level through the side. Do not open it unless you need to.'], ['Between MIN and MAX', 'Clear to light honey color'],
  [['soon', 'A little under MAX, and slowly dropping', 'Normal as the pads wear.', 'Look at the pads before you add anything. | New pads push the level back up.', { j: 'brakes' }],
    ['stop', 'Under MIN, or the red BRAKE light is on', 'Worn-out pads or a leak.', 'Do not drive it. | Look for wet spots at each wheel and along the lines.', { f: ['brakefluid', 0, 0], g: 'brakeLight' }],
    ['soon', 'Dark brown', 'Old and full of water.', 'Have it flushed with fresh DOT fluid of the type on the cap.', { f: ['brakefluid', 0, 0], g: 'softpedal' }]]);
c('parkBrake', 'year', 'Parking brake', 2, { ids: ['brakesR'], ghost: 1 }, 'It is your only backup if the pedal fails. Use it every week so it does not seize.',
  ['Find a gentle hill with nothing behind you. Foot on the brake.', 'Pull the parking brake, shift to N, and slowly lift your foot.', 'Then release it and roll: it should let go fully.'], ['The car stays put', 'It rolls freely after you let go'],
  [['soon', 'The car creeps', 'The cable is loose or the rear pads are worn.', 'Have the cable adjusted and the rear pads checked. | Use a wheel chock on hills until then.', { f: ['brakesR', 0, 0], j: 'rearbrakes' }],
    ['soon', 'A rear wheel drags or smells hot', 'The lever on the caliper is stuck.', 'Free and grease the lever, or replace the caliper. | Do not drive far with it dragging.', { f: ['brakesR', 0, 1], g: 'smellBrake' }]]);
c('batteryTest', 'year', 'Battery and charging test', 5, { ids: ['battery', 'alternator'], open: 'hood' }, 'Do it in October. A battery that is weak in fall is dead in January.',
  ['Car off for a few hours: put a voltmeter on the two posts.', 'Start the engine and read it again.', 'No meter? Parts stores test both for free.'], ['About 12.6 volts resting', 'About 13.5 to 14.8 volts with the engine running'],
  [['soon', 'Under about 12.4 resting', 'It is low or worn.', 'Charge it overnight and test again. | Still low: replace it.', { f: ['battery', 0, 0], j: 'battery' }],
    ['soon', 'Under about 13 with the engine running', 'The alternator is not charging.', 'Check the belt and cables first. | Then have the alternator tested. The car will die once the battery is empty.', { f: ['alternator', 0, 0], g: 'charge' }]]);
c('climate', 'year', 'A/C and heat', 5, { ids: ['ac', 'condenser'], open: 'hood' }, 'Run the A/C a few minutes every month, winter too. It keeps the seals oiled.',
  ['Engine on, A/C on max, fan on high, 5 minutes.', 'Then full heat, fan on high.'], ['Cold, then properly hot', 'No smell and no new noises'],
  [['ok', 'Not cold', 'Low on refrigerant, or the front condenser is blocked.', 'Rinse bugs and leaves off the condenser. | Have the leak found before it is recharged.', { f: ['condenser', 0, 0], g: 'acWarm' }],
    ['soon', 'Grinding or a squeal with the A/C on', 'The compressor clutch or bearing is going.', 'Turn the A/C off. | Have it checked before it takes the belt with it.', { f: ['ac', 0, 0], g: 'acNoise' }],
    ['soon', 'Heat is weak', 'Low coolant or a stuck thermostat.', 'Check the coolant level cold. | Level fine: the thermostat.', { f: ['thermostat', 0, 0], g: 'cold', j: 'thermo' }]]);
c('recall', 'year', 'Recalls', 2, { ids: ['body'] }, 'Recall repairs are free, at any age or mileage.',
  ['Open nhtsa.gov/recalls and type your VIN.', 'The VIN is at the bottom of the windshield, driver side.'], ['No open recalls'],
  [['soon', 'It lists an open recall', 'Hyundai owes you a free repair.', 'Call any Hyundai dealer with the VIN and book it. | It says do not drive or park outside: do exactly that.']]);

/* ── every drive ── */
c('dashLights', 'drive', 'Lights on the dash', 0, { ids: ['dash'], ghost: 1 }, 'Red means stop. Yellow means soon.',
  ['Turn the key to ON and look: they all light up for a moment.', 'Start it and watch them go out.'], ['All of them are out a few seconds after it starts'],
  [['stop', 'Red oil can, red thermometer or red BRAKE', 'No oil pressure, overheating, or a brake problem.', 'Pull over safely and shut it off. | Oil: check the dipstick. Heat: let it cool, do not open the cap. Brakes: check the fluid. | Do not drive on. Tow it.', { g: 'oilLight' }],
    ['stop', 'Check engine light is flashing', 'A misfire is burning up the catalytic converter.', 'Ease off and stop soon. Do not push it. | Spark plugs and coils come first.', { f: ['coils', 0, 0], g: 'misfire', j: 'plugs' }],
    ['soon', 'Check engine light stays on', 'The computer saved a code.', 'Tighten the gas cap. | Read the code with a cheap scanner or free at a parts store. | Look the code up under Diagnose.', { f: ['fuelTank', 0, 1], g: 'cel' }],
    ['soon', 'Battery light', 'It is not charging.', 'Turn off everything you do not need and drive straight home or to a shop.', { f: ['alternator', 0, 0], g: 'charge' }]]);
c('feelBrake', 'drive', 'How the brakes feel', 0, { ids: ['brakesF', 'brakesR', 'brakefluid'], ghost: 1 }, 'You feel a brake problem before you see it.',
  ['On your first stop of the day, on an empty street, brake normally and pay attention.'], ['Firm pedal, straight stop, quiet'],
  [['stop', 'Pedal is soft or sinks', 'Air, a leak, or a bad master cylinder.', 'Do not drive it. | Check the fluid level and look for wet wheels.', { f: ['brakefluid', 0, 0], g: 'softpedal' }],
    ['soon', 'High squeal every stop', 'The wear tabs are touching. The pads are nearly done.', 'Look at the pads this week.', { f: ['brakesF', 0, 0], g: 'brakenoise', j: 'brakes' }],
    ['soon', 'Steering wheel shakes when braking', 'The front discs have uneven thickness.', 'Replace the discs and pads, both sides.', { f: ['brakesF', 0, 0], g: 'shake', j: 'brakes' }],
    ['soon', 'It pulls to one side', 'One caliper is sticking.', 'Feel for the hotter wheel after a drive and have that caliper checked.', { f: ['brakesF', 0, 1], g: 'brakepull' }]]);
c('feelSteer', 'drive', 'How it steers', 0, { ids: ['steering', 'tieRods', 'wheelsF'], ghost: 1 }, 'A car that drifts is wearing its tires out.',
  ['On a flat, straight, empty road hold the wheel lightly for a few seconds.', 'Notice any shake as you speed up.'], ['It tracks straight with the wheel centered', 'No shake at any speed'],
  [['soon', 'It drifts to one side', 'Tire pressure or alignment.', 'Set the pressures first. | Still drifts: alignment.', { g: 'pull' }],
    ['soon', 'Shake at highway speed', 'A wheel is out of balance or a tire is damaged.', 'Look for a bulge or a lost weight. | Have the wheels balanced.', { f: ['wheelsF', 0, 1], g: 'vibeSpeed' }],
    ['stop', 'Loose, or suddenly heavy', 'A worn joint, or the power steering quit.', 'Slow down and pull over. | Have it towed or checked before you drive on.', { f: ['mdps', 0, 0], g: 'heavySteer' }]]);
c('hear', 'drive', 'New sounds', 0, { ids: ['bearings', 'struts', 'swayBar'], ghost: 1 }, 'Turn the radio off for one minute a week.',
  ['Listen at a cold start, then at a steady speed, then over a bump.'], ['The same sounds as last week'],
  [['soon', 'A hum that grows with speed', 'A wheel bearing, or cupped tires.', 'Note if it changes when you curve gently left or right. | Have the bearing checked soon. Grinding or wobble: stop driving.', { f: ['bearings', 0, 0], g: 'hum' }],
    ['soon', 'A clunk over bumps', 'Usually a sway bar link. Could be a ball joint.', 'Have the front end checked for play.', { f: ['swayBar', 0, 0], g: 'clunk' }],
    ['stop', 'A deep knock that speeds up with the engine', 'A rod bearing. It is the worst sound an engine makes.', 'Shut it off. Check the oil. | Do not start it again. Tow it.', { f: ['rods', 0, 0], g: 'knock' }],
    ['soon', 'A rattle for a second at cold start', 'The timing chain is slow to tighten.', 'Check the oil level and change old oil. | Still there: have the chain and tensioner checked.', { f: ['guides', 0, 0], g: 'rattle' }]]);
c('smell', 'drive', 'New smells', 0, { ids: ['valvecover', 'hoses', 'exManifold'], open: 'hood' }, 'Your nose finds leaks first.',
  ['Notice it when you get in, and again when you park and walk past the front.'], ['Nothing'],
  [['soon', 'Sweet, like syrup', 'Coolant leaking onto something hot.', 'Check the level cold and look for the leak.', { f: ['hoses', 1, 0], g: 'smellSweet' }],
    ['soon', 'Burnt oil', 'Oil dripping on the exhaust. Often the valve cover gasket.', 'Check the oil level. | Look at the back edge of the valve cover.', { f: ['valvecover', 0, 0], g: 'smellBurntOil', j: 'vc' }],
    ['stop', 'Gas', 'A fuel leak can catch fire.', 'Stop, shut it off and get away from it. Call for a tow.', { f: ['fuelrail', 0, 0], g: 'fuelsmell' }],
    ['stop', 'Exhaust inside the car', 'Carbon monoxide.', 'Open the windows and pull over. | Do not drive it until the leak is fixed.', { f: ['exManifold', 0, 0], g: 'centerLeak' }],
    ['soon', 'Rotten eggs', 'The catalytic converter is struggling.', 'Read the codes. | Fix any misfire before you replace the converter.', { f: ['cat', 0, 0], g: 'smellEgg' }]]);

export const HABITS = [
  ['Change the oil early', 'Short trips and salted roads are on Hyundai\'s severe-use list. If that is most of your driving, do not stretch it to 7,500 miles.'],
  ['Drive gently until it is warm', 'No cold idling for 10 minutes. Start it, wait for a steady idle, then keep it easy for the first few miles.'],
  ['Wash the salt off', 'Underside spray every couple of weeks in winter, and once in spring.'],
  ['Fix small things small', 'A torn boot, a loose clamp, a chip in the glass. Each one left alone turns into the expensive version.'],
  ['Write it down', 'Log every oil top-up and repair. A pattern shows up on paper long before it shows up on the road.'],
];
export const CHECK_SOURCES = [
  ['2018 Elantra owner\'s manual: owner checks and mileage schedule', 'https://www.carmanualsonline.info/hyundai-elantra-2018-owner-s-manual/?srch=maintenance+schedule'],
  ['Hyundai 2018 Elantra quick reference guide: service intervals', 'https://www.dezosmanuals.com/wp-content/uploads/2021/07/2018-Hyundai-Elantra-AD-QRG.pdf'],
  ['NHTSA: tire pressure, tread and aging', 'https://www.nhtsa.gov/vehicle-safety/tires'],
  ['AAA: reading tire wear and the quarter test', 'https://exchange.aaa.com/?p=3354'],
];
