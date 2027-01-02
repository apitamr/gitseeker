{
  description = "A terminal UI for git with vim keys, side by side diffs and staging by line";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      # scripts/update-flake.sh writes the version and the checksums for each release.
      version = "0.6.2";
      builds = {
        aarch64-darwin = {
          target = "macos-arm64";
          sha256 = "a9736da7553ac463ae890b7a4203157d1768559f7a0cf5ef7ad2a50544087592"; # macos-arm64
        };
        x86_64-linux = {
          target = "linux-x86_64";
          sha256 = "0cab752da3cb6f4491b2681dee7963adcc940a7a23d97a4523b8a2c21ed9a9fe"; # linux-x86_64
        };
        aarch64-linux = {
          target = "linux-arm64";
          sha256 = "bb06784f3346b77be2d5d0d0e637542437806d32fa74016d907c19963f8a549b"; # linux-arm64
        };
      };
    in
    {
      # The programs of the release, because nixpkgs has no Blood to build them with.
      packages = builtins.mapAttrs (system: build: {
        default = nixpkgs.legacyPackages.${system}.callPackage (
          {
            lib,
            stdenvNoCC,
            fetchurl,
            makeWrapper,
            git,
          }:
          stdenvNoCC.mkDerivation {
            pname = "gitseeker";
            inherit version;
            src = fetchurl {
              url = "https://github.com/apitamr/gitseeker/releases/download/v${version}/gitseeker-${build.target}.tar.gz";
              inherit (build) sha256;
            };
            sourceRoot = ".";
            nativeBuildInputs = [ makeWrapper ];
            # Stripping would break the signature that macOS asks for.
            dontStrip = true;
            installPhase = ''
              runHook preInstall
              install -Dm755 gitseeker -t $out/bin
              install -Dm644 LICENSE THIRD-PARTY-NOTICES.md -t $out/share/licenses/gitseeker
              wrapProgram $out/bin/gitseeker --suffix PATH : ${lib.makeBinPath [ git ]}
              runHook postInstall
            '';
            doInstallCheck = true;
            installCheckPhase = ''
              test "$($out/bin/gitseeker --version)" = "gitseeker ${version}"
            '';
            meta = {
              description = "A terminal UI for git with vim keys, side by side diffs and staging by line";
              homepage = "https://github.com/apitamr/gitseeker";
              license = lib.licenses.mit;
              sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
              platforms = [ system ];
              mainProgram = "gitseeker";
            };
          }
        ) { };
      }) builds;
    };
}
