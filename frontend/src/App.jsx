import { useEffect, useState } from "react";

import legacyShellDocument from "./legacy-shell.html?raw";

function createLegacyShellMarkup() {
  const documentNode = new DOMParser().parseFromString(
    legacyShellDocument,
    "text/html",
  );
  documentNode.querySelectorAll("script").forEach((node) => node.remove());
  return documentNode.body.innerHTML;
}

const legacyShellMarkup = createLegacyShellMarkup();

export default function App() {
  const [bootstrapError, setBootstrapError] = useState("");

  useEffect(() => {
    let active = true;

    import("./legacy/app.js").catch((error) => {
      console.error(error);
      if (active) {
        setBootstrapError(
          "화면 초기화에 실패했습니다. 브라우저를 새로고침해 주세요.",
        );
      }
    });

    return () => {
      active = false;
    };
  }, []);

  return (
    <>
      <div dangerouslySetInnerHTML={{ __html: legacyShellMarkup }} />
      {bootstrapError ? (
        <div className="react-bootstrap-error" role="alert">
          {bootstrapError}
        </div>
      ) : null}
    </>
  );
}
