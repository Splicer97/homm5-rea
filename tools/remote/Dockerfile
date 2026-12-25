# Build image for tools/remote/test.sh (image h5ci-sdk:<hash of this file>).
#   .NET SDK 10.0.402: builds and runs the solution and its tests.
FROM mcr.microsoft.com/dotnet/sdk:10.0.402
# ICU culture data as on a Windows player's PC (culture-aware ordering must match), no telemetry / first-run noise.
ENV LANG=en_US.UTF-8 \
    DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DOTNET_GENERATE_ASPNET_CERTIFICATE=false \
    HOME=/home/ci NUGET_PACKAGES=/nuget
RUN mkdir -p /home/ci /nuget && chmod 1777 /home/ci /nuget && dotnet --list-sdks && dotnet --list-runtimes
