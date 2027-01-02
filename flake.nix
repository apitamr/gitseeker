{
  description = "A terminal UI for git with vim keys, side by side diffs and staging by line";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      # scripts/update-flake.sh writes the version and the checksums for each release.
      version = "0.6.1";
      builds = {
        aarch64-darwin = {
          target = "macos-arm64";
          sha256 = "769c5668857032fdd0b4234d6186911d9741445c80e5a645da7654acf0ccdd56"; # macos-arm64
        };
        x86_64-linux = {
          target = "linux-x86_64";
          sha256 = "6db7c20ee97acb23b2912976afb55cc5438e44b9415338b5342cee2591acd962"; # linux-x86_64
        };
        aarch64-linux = {
          target = "linux-arm64";
          sha256 = "68975f392012b1c16b9068b50f59018b73daaf4e40dfd8e1440e7bdd44c4635c"; # linux-arm64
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
