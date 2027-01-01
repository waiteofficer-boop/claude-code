// "Cidade da Moeda" v2: mundo texturizado (fotos CC0), bonecos de "plástico", luz de ambiente (env map) + sol de fim de tarde.
import React, { useMemo, useState, useEffect } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { World, SKY_HOR } from "./world";
import { Director, FLASH_AT } from "./story";
import { preload } from "./tex";

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene, gl } = useThree();
  const [pronto, setPronto] = useState(false);
  const [h] = useState(() => delayRender("texturas"));
  useEffect(() => { preload().then(() => { setPronto(true); continueRender(h); }); }, [h]);
  const dir = useMemo(() => {
    if (!pronto) return null;
    gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 0.92;
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    (scene as any).environmentIntensity = 0.32;
    scene.fog = new THREE.Fog(SKY_HOR, 80, 360);
    return new Director(new World());
  }, [gl, scene, pronto]);
  if (!dir) return null;
  dir.update(f, camera as THREE.PerspectiveCamera);
  return <primitive object={dir.w.root} dispose={null} />;
};

export const HatTown: React.FC = () => {
  const f = useCurrentFrame();
  const flash = f >= FLASH_AT && f < FLASH_AT + 4 ? [0.9, 0.65, 0.4, 0.15][f - FLASH_AT] : 0;
  return (
    <AbsoluteFill style={{ background: SKY_HOR }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 50, near: 0.2, far: 1500 }}>
        <Inner />
      </ThreeCanvas>
      {flash > 0 && <AbsoluteFill style={{ background: "#ffffff", opacity: flash }} />}
    </AbsoluteFill>
  );
};
