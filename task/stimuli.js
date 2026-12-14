// Stimuli for the PROTOTYPE. Four counterbalanced versions (A-D), each with
// two 15-word study lists and a short learning passage with quiz items.
// Words are common concrete English nouns, no word repeats across versions.
// Before real use these lists must be matched on frequency, length and
// concreteness from a published norm set (see docs/protocol.md, section 5).
const STIMULI = {
  A: {
    lists: [
      ["anchor", "basket", "candle", "donkey", "feather", "garden", "hammer", "island", "jacket", "kettle", "ladder", "mirror", "napkin", "orange", "pillow"],
      ["rabbit", "saddle", "tunnel", "violin", "wallet", "button", "carpet", "dragon", "engine", "forest", "guitar", "helmet", "insect", "jungle", "lemon"],
    ],
    passage: "Bees communicate the location of food with a 'waggle dance'. The angle of the dance relative to vertical shows the direction of the food relative to the sun, and the length of the waggle run signals distance. Colonies use this to send foragers to the richest flower patches.",
    quiz: [
      { q: "What does the angle of the waggle dance indicate?", options: ["Distance", "Direction relative to the sun", "Type of flower", "Hive temperature"], answer: 1 },
      { q: "What does the length of the waggle run signal?", options: ["Distance", "Danger", "Time of day", "Colony size"], answer: 0 },
      { q: "Who is the dance mainly for?", options: ["The queen", "Foragers", "Drones", "Larvae"], answer: 1 },
      { q: "The direction is coded relative to what?", options: ["The moon", "Magnetic north", "The sun", "The hive entrance"], answer: 2 },
    ],
  },
  B: {
    lists: [
      ["marble", "needle", "oyster", "pencil", "rocket", "silver", "teapot", "umbrella", "valley", "window", "zipper", "bottle", "camera", "desert", "eagle"],
      ["falcon", "glove", "harbor", "iron", "jewel", "kitten", "lantern", "meadow", "nickel", "onion", "parrot", "quilt", "river", "spoon", "tiger"],
    ],
    passage: "Suspension bridges hang their deck from vertical cables attached to two main cables. The main cables run over tall towers and are anchored at each end, so the deck's weight becomes tension in the cables and compression in the towers.",
    quiz: [
      { q: "What hangs the deck of a suspension bridge?", options: ["Arches", "Vertical cables", "Pillars under every span", "Floating pontoons"], answer: 1 },
      { q: "Where are the main cables anchored?", options: ["At each end", "At the middle", "On the deck", "Under the river"], answer: 0 },
      { q: "The towers are mainly loaded in…", options: ["Tension", "Torsion", "Compression", "Shear only"], answer: 2 },
      { q: "The deck's weight becomes what in the cables?", options: ["Heat", "Compression", "Tension", "Bending"], answer: 2 },
    ],
  },
  C: {
    lists: [
      ["apron", "barrel", "cabin", "daisy", "elbow", "fossil", "goat", "hockey", "igloo", "jigsaw", "koala", "lobster", "magnet", "nest", "otter"],
      ["peanut", "radio", "salmon", "towel", "vessel", "walnut", "badge", "cactus", "dolphin", "easel", "fiddle", "grape", "hut", "ink", "jar"],
    ],
    passage: "Ocean tides are caused mainly by the Moon's gravity pulling on Earth's water. Most coasts get two high tides a day. When the Sun and Moon line up, at new and full moon, their pulls add up and produce larger 'spring' tides.",
    quiz: [
      { q: "What mainly causes ocean tides?", options: ["Wind", "The Moon's gravity", "Earth's rotation alone", "Ocean currents"], answer: 1 },
      { q: "How many high tides do most coasts get per day?", options: ["One", "Two", "Four", "It varies randomly"], answer: 1 },
      { q: "When do spring tides occur?", options: ["Only in spring", "At new and full moon", "At quarter moon", "During storms"], answer: 1 },
      { q: "Spring tides are…", options: ["Smaller", "Larger", "The same", "Absent near the equator"], answer: 1 },
    ],
  },
  D: {
    lists: [
      ["kayak", "lizard", "mitten", "noodle", "olive", "pebble", "racket", "scarf", "trumpet", "vase", "whistle", "bucket", "clock", "drum", "fence"],
      ["giraffe", "honey", "icicle", "jeep", "kite", "lamp", "mask", "nut", "owl", "piano", "rope", "sock", "tent", "van", "wheel"],
    ],
    passage: "Vaccines train the immune system by exposing it to a harmless piece or version of a pathogen. Memory cells formed during this exposure let the body respond faster and more strongly if the real pathogen appears later.",
    quiz: [
      { q: "What does a vaccine expose the immune system to?", options: ["The full disease", "A harmless piece or version of a pathogen", "Antibiotics", "Vitamins"], answer: 1 },
      { q: "Which cells allow a faster later response?", options: ["Red blood cells", "Memory cells", "Nerve cells", "Skin cells"], answer: 1 },
      { q: "Compared with a first exposure, the later response is…", options: ["Slower", "Faster and stronger", "Identical", "Absent"], answer: 1 },
      { q: "The 'real pathogen' appearing later is met by…", options: ["No response", "A trained response", "Only fever", "Only antibiotics"], answer: 1 },
    ],
  },
};

// Scripted assistant replies (no model is called).
const ASSISTANT_SCRIPT = {
  save_list: "Done. I've saved this list for you. (Demo: saved lists are NOT shown at the memory test.)",
  memory_tip: "Tip: link each word to the next in a short silly story, e.g. the first word holding the second.",
  summarise: "Summary: the passage has one main mechanism and two supporting facts. Try to say the mechanism in your own words.",
  explain: "Think about cause and effect: what makes the thing happen, and what changes as a result?",
  unavailable: "The assistant is switched off for this session.",
};
