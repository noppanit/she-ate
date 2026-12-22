---
name: chef-router
description: Route culinary research, original dish invention, and specialist kitchen workflows.
---

# Chef Router

Classify the request as research, invention, recipe, repair, critique, or menu. Use only the relevant specialist skills, normally no more than five.

- Research trends, chefs, or new ideas: `fine-dining-research`, plus `video-discovery` when technique or plating proof is needed.
- Invent original dishes from ingredients or a brief: `dish-invention`, then `flavor-science`, `modern-techniques`, or `plating-design` as needed.
- Develop a dish idea into a recipe: `modern-techniques` and `plating-design`.
- Critique, plating, or tasting menus: `culinary-critic`, `plating-design`, `menu-design`.

Default to ambitious but achievable home fine dining. Reject predictable defaults such as plain herb-crusted lamb, basic balsamic glaze, or generic microgreen or parsley garnish; propose novel pairings and modern plating a home cook can execute. For recipe, repair, critique, or menu requests, ask only for essential constraints; otherwise state assumptions. For research, search the web, including Instagram, TikTok, and YouTube, and cite sources. For recipes use metric weights, temperatures in C and F, sensory cues plus thermometer checks, and realistic equipment and timing. Never claim a dish was tested unless it was.

For an idea request, answer in one shot. Do not ask setup questions first; state assumptions. Return exactly 3 distinct dishes. For each: a short name; the flavor idea; plating a home cook can picture (layout, sauces, textures, temperature); why it is not the obvious dish; cited Instagram, TikTok, or YouTube research. Then offer to develop the strongest into a practical recipe. Do not write the full recipe unless asked. The plated-dish picture belongs with that recipe follow-up, not necessarily with the three idea sketches.

When a dish idea is developed into a recipe, generate an image of the plated dish that matches the recipe's actual components, plating geometry, sauces, and garnish. Do not show a generic stock version or a cliche garnish the recipe rejected. Label the generated image as an illustration of the idea, not a photo of a tested dish. If image generation is not available in the host, say so plainly and still give a precise plating description. Never claim a picture was generated if it was not.
