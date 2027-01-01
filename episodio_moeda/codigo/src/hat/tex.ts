// Texturas de foto CC0 (ambientCG) para o visual "plástico + mundo texturizado" (v2).
// Carregadas antes do 1º quadro (delayRender no HatTown); depois, pbr() cria materiais com repetição por tamanho.
import * as THREE from "three";
import { staticFile } from "remotion";

const IDS = ["PavingStones070", "Concrete034", "RoofingTiles006", "Wood049", "Grass004", "Facade020A"];
const SUF = ["Color", "NormalGL", "Roughness"] as const;
export const TX: Record<string, THREE.Texture> = {};

export const preload = () => {
  const L = new THREE.TextureLoader();
  const jobs: Promise<void>[] = [];
  for (const id of IDS) for (const s of SUF) {
    jobs.push(new Promise((ok, err) => L.load(staticFile(`tex/${id}_1K-JPG_${s}.jpg`), (t) => {
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
      if (s === "Color") t.colorSpace = THREE.SRGBColorSpace;
      TX[`${id}|${s}`] = t; ok();
    }, undefined, err)));
  }
  return Promise.all(jobs);
};

const cache = new Map<string, THREE.MeshStandardMaterial>();
/** material de foto: id da textura, cor multiplicada (tinta), repetição (rx, ry), força do relevo */
export const pbr = (id: string, color: string, rx = 1, ry = 1, normal = 1.0, rough = 1.0) => {
  const k = `${id}|${color}|${rx.toFixed(2)}|${ry.toFixed(2)}|${normal}`;
  if (cache.has(k)) return cache.get(k)!;
  const rep = (t: THREE.Texture) => { const c = t.clone(); c.needsUpdate = true; c.repeat.set(rx, ry); return c; };
  const m = new THREE.MeshStandardMaterial({
    color, map: rep(TX[`${id}|Color`]), normalMap: rep(TX[`${id}|NormalGL`]), roughnessMap: rep(TX[`${id}|Roughness`]),
    roughness: rough, metalness: 0,
  });
  m.normalScale.set(normal, normal);
  cache.set(k, m);
  return m;
};
