import mermaid from "./vendor/mermaid/mermaid.esm.min.mjs";
await document.fonts.load('400 15px Inter');
mermaid.initialize({startOnLoad:false,securityLevel:"strict",theme:"base",themeVariables:{fontFamily:"Inter, Arial, sans-serif",fontSize:"15px",primaryColor:"#F7F7F5",primaryTextColor:"#363636",primaryBorderColor:"#737373",lineColor:"#737373",secondaryColor:"#FFFFFF",tertiaryColor:"#FFFFFF"}});
try { await mermaid.run({querySelector:".sr-page .mermaid"}); }
catch (error) { console.error("Mermaid could not render; diagram source remains available.", error); }
