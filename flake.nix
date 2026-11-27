{
  description = "A tiny, fully typed service registry for Python";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-25.11";

  outputs =
    { nixpkgs, ... }:
    let
      lib = nixpkgs.lib;
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "x86_64-darwin"
        "aarch64-darwin"
      ];
      forAllSystems = lib.genAttrs systems;
    in
    {
      devShells = forAllSystems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          pinnedUv = pkgs.writeShellScriptBin "uv" ''
            exec ${pkgs.uv}/bin/uv tool run --from uv==0.12.4 uv "$@"
          '';
        in
        {
          default = pkgs.mkShell {
            packages = [
              pkgs.python314
              pinnedUv
              pkgs.git
            ];

            UV_PYTHON_PREFERENCE = "only-system";
            UV_PYTHON_DOWNLOADS = "never";
          };
        }
      );
    };
}
