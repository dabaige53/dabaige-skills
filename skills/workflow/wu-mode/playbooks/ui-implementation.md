### UI implementation

**Follow the project's design system. Make every visual element earn its place.**

1. Inspect the existing design system, components, typography, color tokens, and interaction patterns. Reuse them. Do not change an existing design merely to satisfy a global preference.
2. Apply the **principle-experience-first** skill. Establish hierarchy through layout and typography.
   - Do not add decorative bars, borders, gradients, icons, or badges that convey no information.
   - Represent the same state once.
   - Do not add subtitles, descriptions, annotations, or disclaimers unless they provide new information or meet a compliance requirement.
3. Apply the following visual defaults unless the user or project specifies otherwise:
   - Use sentence case. Make the heading the first label in its section.
   - Use regular and medium font weights only.
   - Use Lucide icons by default.
   - Place icons directly in the layout, without rounded containers.
   - Do not use gradients, glow effects, or nested cards.
   - Use existing semantic color tokens. Define color values in the theme. Do not use hex color codes.
   - Reserve shadows for floating elements.
4. Check motion and interaction:
   - Keep transitions under 300 ms.
   - Make exits faster than entrances.
   - Do not use bounce effects.
   - Scale buttons to 0.97 when pressed.
   - Move keyboard highlights immediately. Use sliding transitions only for mouse interaction.
5. Verify the changed interface on the matching surface within the current task's authorization. If exact visual equivalence is required, use the **Visual parity** playbook.

**Reply:** what changed, how it was verified, and any remaining visual or interaction issues.
