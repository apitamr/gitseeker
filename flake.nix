{
  description = "A terminal UI for git with vim keys, side by side diffs and staging by line";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      # scripts/update-flake.sh writes the version and the checksums for each release.
      version = "0.6.3";
      builds = {
        aarch64-darwin = {
          target = "macos-arm64";
          sha256 = "d4463b072c98c95898a82619bde8504a177385d3f2b9db533d84a2db321f57a7"; # macos-arm64
        };
        x86_64-linux = {
          target = "linux-x86_64";
          sha256 = "bdbd3a73ec8ad84191a80fc85ec14222659fe3344d5a26093c32bd393a00b9ce"; # linux-x86_64
        };
        aarch64-linux = {
          target = "linux-arm64";
          sha256 = "ddb785811f2b9169ecea176c2cd08cb5fce9773dcf8454eeab51e20a7cb62a20"; # linux-arm64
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
