"""Tiny glTF 2.0 (.glb) writer: just what the Betamax asset builders need."""
import json, struct
import numpy as np

CT = {np.dtype('float32'): 5126, np.dtype('uint16'): 5123, np.dtype('uint32'): 5125, np.dtype('uint8'): 5121}

class GLB:
    def __init__(self):
        self.j = {"asset": {"version": "2.0", "generator": "betamax-tools"}, "scene": 0, "scenes": [{"nodes": []}],
                  "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [{}], "materials": []}
        self.bin = bytearray()

    def acc(self, arr, typ, target=None, minmax=False, normalized=False):
        arr = np.ascontiguousarray(arr)
        while len(self.bin) % 4: self.bin.append(0)
        off = len(self.bin); self.bin += arr.tobytes()
        bv = {"buffer": 0, "byteOffset": off, "byteLength": arr.nbytes}
        if target: bv["target"] = target
        self.j["bufferViews"].append(bv)
        n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[typ]
        a = {"bufferView": len(self.j["bufferViews"]) - 1, "componentType": CT[arr.dtype], "count": arr.size // n, "type": typ}
        if normalized: a["normalized"] = True
        if minmax:
            r = arr.reshape(-1, n)
            a["min"] = [float(x) for x in r.min(0)]; a["max"] = [float(x) for x in r.max(0)]
        self.j["accessors"].append(a)
        return len(self.j["accessors"]) - 1

    def node(self, **kw):
        self.j["nodes"].append(kw); return len(self.j["nodes"]) - 1

    def material(self, name, color=(0.8, 0.8, 0.8, 1), metallic=0.0, rough=0.8, emissive=None, double=False):
        m = {"name": name, "pbrMetallicRoughness": {"baseColorFactor": list(color), "metallicFactor": metallic, "roughnessFactor": rough}}
        if emissive: m["emissiveFactor"] = list(emissive)
        if double: m["doubleSided"] = True
        self.j["materials"].append(m); return len(self.j["materials"]) - 1

    def mesh(self, name, prims):
        """prims: list of dict(pos, nrm, idx, uv=None, uv2=None, joints=None, weights=None, color=None, material=None)"""
        out = []
        for p in prims:
            at = {"POSITION": self.acc(np.asarray(p["pos"], np.float32), "VEC3", 34962, True),
                  "NORMAL": self.acc(np.asarray(p["nrm"], np.float32), "VEC3", 34962)}
            if p.get("uv") is not None: at["TEXCOORD_0"] = self.acc(np.asarray(p["uv"], np.float32), "VEC2", 34962)
            if p.get("uv2") is not None: at["TEXCOORD_1"] = self.acc(np.asarray(p["uv2"], np.float32), "VEC2", 34962)
            if p.get("color") is not None: at["COLOR_0"] = self.acc(np.asarray(p["color"], np.float32), "VEC4", 34962)
            if p.get("joints") is not None:
                at["JOINTS_0"] = self.acc(np.asarray(p["joints"], np.uint16), "VEC4", 34962)
                at["WEIGHTS_0"] = self.acc(np.asarray(p["weights"], np.float32), "VEC4", 34962)
            idx = np.asarray(p["idx"]); idx = idx.astype(np.uint32 if idx.max() > 65535 else np.uint16)
            pr = {"attributes": at, "indices": self.acc(idx, "SCALAR", 34963)}
            if p.get("material") is not None: pr["material"] = p["material"]
            out.append(pr)
        self.j["meshes"].append({"name": name, "primitives": out}); return len(self.j["meshes"]) - 1

    def save(self, path):
        j = self.j
        for k in ("materials", "meshes"):
            if not j[k]: del j[k]
        while len(self.bin) % 4: self.bin.append(0)
        j["buffers"][0]["byteLength"] = len(self.bin)
        js = json.dumps(j, separators=(",", ":")).encode()
        while len(js) % 4: js += b" "
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(self.bin)))
            f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
            f.write(struct.pack("<II", len(self.bin), 0x004E4942)); f.write(self.bin)

def quat_from_mat(R):
    """3x3 rotation (columns = axes) -> quaternion xyzw"""
    m = R; t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = np.sqrt(t + 1.0) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = np.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = np.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = np.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    q = np.array(q, np.float64); return q / np.linalg.norm(q)
