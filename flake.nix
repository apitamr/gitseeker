{
  description = "A terminal UI for git with vim keys, side by side diffs and staging by line";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      # scripts/update-flake.sh writes the version and the checksums for each release.
      version = "0.6.0";
      builds = {
        aarch64-darwin = {
          target = "macos-arm64";
          sha256 = "a25bafe00058105a50cc1416d70180a44cbec2e34e306cea1518fd91e8a14ea4"; # macos-arm64
        };
        x86_64-linux = {
          target = "linux-x86_64";
          sha256 = "b13bafd9c8ba0e9062a728f1ecc1111a54e28ebe549c5b22caeb009d277be6dc"; # linux-x86_64
        };
        aarch64-linux = {
          target = "linux-arm64";
          sha256 = "1da6aac74efa919a2bcd0ce6e9db6a3bea82840183dd463879274bd71d08c477"; # linux-arm64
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
