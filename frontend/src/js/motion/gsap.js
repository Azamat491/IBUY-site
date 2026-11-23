import { gsap } from "gsap";
import { ScrambleTextPlugin } from "gsap/ScrambleTextPlugin";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";

gsap.registerPlugin(ScrollTrigger, SplitText, ScrambleTextPlugin);

// Кривые и длительности совпадают с токенами в tokens.css.
gsap.defaults({ ease: "power3.out", duration: 1.2 });
gsap.config({ force3D: true });

export { gsap, ScrollTrigger, SplitText };
