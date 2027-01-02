{
  description = "A terminal UI for git with vim keys, side by side diffs and staging by line";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      # scripts/update-flake.sh writes the version and the checksums for each release.
      version = "0.5.0";
      builds = {
        aarch64-darwin = {
          target = "macos-arm64";
          sha256 = "9a3d10bb3b09aeea4086cfc8c6f0276c619302dc09117fd5b1a10ef5cd20a3a0"; # macos-arm64
        };
        x86_64-linux = {
          target = "linux-x86_64";
          sha256 = "ab2499ffb8da2635a61d7f1f97c15e360cd493a012a7a3bb8cfe2b4ee8dd2c7e"; # linux-x86_64
        };
        aarch64-linux = {
          target = "linux-arm64";
          sha256 = "8efcbcf7ab420802b6f75af84bab70ff4e00364475b1e52859a9e314bffd1d05"; # linux-arm64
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
