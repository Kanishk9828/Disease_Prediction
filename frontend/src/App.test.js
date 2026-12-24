import { GROUPS, label } from "./lib/symptoms";
import { symptoms } from "../../deploy/labels.json";

test("every symptom the model knows is offered once, with its own label", () => {
  const keys = GROUPS.flatMap(([, k]) => k);
  expect([...keys].sort()).toEqual([...symptoms].sort());
  expect(new Set(keys.map(label)).size).toBe(keys.length);
});
