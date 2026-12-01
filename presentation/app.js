import accounts from "./accounts.js";
import matching from "./matching.js";
import collaboration from "./collaboration.js";
import deliverables from "./deliverables.js";

const container = document.querySelector("#features");

for (const feature of [accounts, matching, collaboration, deliverables]) {
  const section = document.createElement("section");
  const heading = document.createElement("h2");
  heading.textContent = feature.title;
  section.append(heading);

  const list = document.createElement("ul");
  for (const screen of feature.screens) {
    const item = document.createElement("li");
    item.textContent = screen;
    list.append(item);
  }
  section.append(list);
  container.append(section);
}
