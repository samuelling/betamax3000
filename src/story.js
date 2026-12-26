// One story, told backwards. The tapes are Nell Sylvia's, who filmed weddings before the war. She can only watch them; you can go in. Every chapter leaves a question, and the one before it in
// time has the answer. In most of them the tape has to stop once, because the answer belongs to somebody else: those are the turns.
// Only words and numbers in here, because tools/sounds.mjs reads it too, to find out which chapter needs which of her lines. A line is [seconds after the last one, what she says, and who says it if it is not her].
export const NELL = 'Nell';
/** open: over the still picture, before the tape catches. run: once you have legs. at: when the tape gets back to that second. end: on the way home */
export const STORY = {
  beach: { open: [[.9, 'This is the last tape. This is how it ends.'], [.5, 'I can only watch it. You can go in.']], run: [[2.6, 'Take it back. All the way, to before anybody picked up a phone.']], end: [[1.6, 'We were dug in before the first boat showed. We knew which beach. I never asked how.']] },
  ship: { open: [[.9, 'One in the morning, the same night. This is the ship they came on.'], [.5, 'Thirty of ours found her in the dark, in a storm, to the mile. Somebody told them where to look.']], end: [[1.6, 'It was on a list. Every ship, every hour, one beach. It came home by helicopter the afternoon before.']] },
  sandwich: { open: [[.9, 'East Sandwich, the afternoon before. Ten men and a list, on their way back from Texas.'], [.4, 'They got as far as the trees behind the church.']], at: [[95, 'Watch the church.']], end: [[1.6, 'It was counted on a roof in Galveston, by somebody who was good at counting.']] },
  port: { open: [[.9, 'So that is how the list was made. This is how it got off the dock.']], end: [[1.6, 'They went to Galveston because of what happened the day before. I would have gone too.']] },
  bomb: { open: [[.9, 'Twenty past four, on a Wednesday. Boston is twenty-five miles away.'], [.6, 'I have watched this one a hundred times. It does not say who did it.']], end: [[1.6, 'It only says there was an afternoon before it. And a morning.']] },
  ash: { open: [[.9, 'The same day, before sunrise. Two camps asleep in the pines, and a dozen of ours on the path.'], [.5, 'Nobody had shot anybody yet. Then somebody put a foot wrong.']], end: [[1.6, 'That is as far back as the war goes. Before that it was only summer.']] },
  home: { open: [[1.2, 'August. This one runs the right way round.']] }
};
/** Where a tape has to stop. key: the mission (ms/index.js). tau: when. shot: Nell's footage of the place, from where, at what, how wide at first and at last. eye: the eyes it goes into, and which way
 *  they look; pose: how they stand. stop: what she says when she stops it; cut: over the footage; back: when you are yourself again. gift: what you still have in your hands afterwards */
export const TURNS = {
  sandwich: [{ key: 'steeple', tau: 82.4, who: 'Constance Hoxie', choose: ['There is somebody in the steeple', 'Go up'], shot: { at: [-50.5, 5.4, 18.5], to: [-42, 1.5, -23.6], fov: [36, 4.4] }, eye: [-42, 1.66, -23.95, Math.PI], stop: [[.25, 'Stop. Stop the tape.']], cut: [[.5, 'I filmed that steeple until it came down.'], [.35, "They're shooting at the steeple. There's nobody up there!", 'Lt. Freeman'], [.4, 'Look at the belfry. There is somebody up there.']], after: [[.8, 'Thirty-one years she rang that bell. None of us ever looked up.']], back: [[1.4, 'The list got out because of her. Now find out who wrote it.']], gift: ['mk22', 5, 15, 'Her rifle'] }]
};
