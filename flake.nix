{
  description = "Baldur: CAD, rendering, and PCB tools";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
      ];
      forAll = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
      # OCP wheels from PyPI load these at import time.
      ocpLibs =
        pkgs:
        pkgs.lib.makeLibraryPath [
          pkgs.libGL
          pkgs.libx11
          pkgs.stdenv.cc.cc.lib
          pkgs.zlib
        ];
    in
    {
      devShells = forAll (pkgs: {
        # Headless renders only: `nix develop .#render`
        render = pkgs.mkShell {
          packages = [
            pkgs.uv
            pkgs.blender
          ];
          LD_LIBRARY_PATH = ocpLibs pkgs;
        };

        default = pkgs.mkShell {
          packages = [
            pkgs.uv
            pkgs.blender
            pkgs.freecad
            pkgs.librepcb
          ];
          LD_LIBRARY_PATH = ocpLibs pkgs;
        };
      });
    };
}
