#include "StarterGame.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformFileManager.h"
#include "HighResScreenshot.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Modules/ModuleManager.h"
#include "Sound/SoundWaveProcedural.h"
#include "UnrealClient.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, Starter, "Starter");

namespace
{
	const FVector2D FireAt(2.6, -3);
	FVector World(const FVector2D& P, double Z = 0) { return FVector(-P.Y * 100, P.X * 100, Z); }		// rules in metres, the world in centimetres
	double Yaw(double Face) { return FMath::RadiansToDegrees(FMath::Atan2(FMath::Cos(Face), -FMath::Sin(Face))); }
}

AStarterGameMode::AStarterGameMode() { PrimaryActorTick.bCanEverTick = true; DefaultPawnClass = nullptr; HUDClass = AStarterHUD::StaticClass(); }

UStaticMeshComponent* AStarterGameMode::Shape(const TCHAR* Kind, USceneComponent* To, FVector At, FVector Size, FLinearColor Colour, bool bShadow)
{
	UStaticMeshComponent* M = NewObject<UStaticMeshComponent>(Stage); M->SetMobility(EComponentMobility::Movable); M->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Kind, Kind))); M->SetupAttachment(To); M->SetRelativeLocation(At); M->SetRelativeScale3D(Size / 100); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->SetCastShadow(bShadow);
	UMaterialInstanceDynamic* C = UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial")), M); C->SetVectorParameterValue(TEXT("Color"), Colour); M->SetMaterial(0, C); M->RegisterComponent(); return M;
}

void AStarterGameMode::Crowd(const TCHAR* Kind, FLinearColor Colour, int32 Count, TFunctionRef<bool(FRandomStream&, FTransform&)> Place, bool bShadow)
{
	UInstancedStaticMeshComponent* M = NewObject<UInstancedStaticMeshComponent>(Stage); M->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Kind, Kind))); M->SetupAttachment(Stage->GetRootComponent()); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->SetCastShadow(bShadow);
	UMaterialInstanceDynamic* C = UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial")), M); C->SetVectorParameterValue(TEXT("Color"), Colour); M->SetMaterial(0, C); M->RegisterComponent();
	TArray<FTransform> All; for (int32 I = 0; I < Count; I++) { FTransform T; if (Place(Look, T)) All.Add(T); } M->AddInstances(All, false);
}

void AStarterGameMode::Land()
{
	USceneComponent* R = Stage->GetRootComponent(); const auto Light = [&](auto* C) { C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(R); return C; };
	auto* Sun = Light(NewObject<UDirectionalLightComponent>(Stage)); Sun->SetRelativeRotation(FRotator(-17, 152, 0)); Sun->SetIntensity(3.2f); Sun->SetLightColor(FLinearColor(1, .68f, .42f)); Sun->SetAtmosphereSunLight(true); Sun->RegisterComponent();
	auto* Air = NewObject<USkyAtmosphereComponent>(Stage); Air->SetupAttachment(R); Air->RegisterComponent(); auto* Sky = Light(NewObject<USkyLightComponent>(Stage)); Sky->SetRealTimeCaptureEnabled(true); Sky->SetIntensity(6.5f); Sky->SetLightColor(FLinearColor(.72f, .84f, 1)); Sky->RegisterComponent();
	auto* Fog = NewObject<UExponentialHeightFogComponent>(Stage); Fog->SetupAttachment(R); Fog->SetFogDensity(.012f); Fog->SetFogHeightFalloff(.08f); Fog->SetVolumetricFog(true); Fog->RegisterComponent();
	Fire = Light(NewObject<UPointLightComponent>(Stage)); Fire->SetIntensityUnits(ELightUnits::Candelas); Fire->SetUseTemperature(true); Fire->SetTemperature(2100); Fire->SetAttenuationRadius(1600); Fire->SetSourceRadius(18); Fire->SetRelativeLocation(World(FireAt, 70)); Fire->RegisterComponent();
	Shape(TEXT("Cube"), R, FVector(6000, 0, -50), FVector(60000, 60000, 100), FLinearColor(.055f, .062f, .035f));
	// near: grass thick at the edges, thin where people walk. middle: groups of trees with gaps. far: three rows of hills, each paler through the haze
	const auto Way = [](const FVector& P) { return FMath::Abs(P.Y - FMath::Sin(P.X / 900) * 60) < 130 || FVector2D(P.X, P.Y).Size() < 480; };
	for (const FLinearColor& C : { FLinearColor(.10f, .13f, .05f), FLinearColor(.17f, .16f, .07f) }) Crowd(TEXT("Cone"), C, 9000, [&](FRandomStream& D, FTransform& T) { const FVector P(D.FRandRange(-2200, 3800), D.FRandRange(-2600, 2600), 0); if (Way(P) && D.FRand() > .06) return false; const double H = 14 + FMath::Square(D.FRand()) * 44; T = FTransform(FRotator(D.FRandRange(-14, 14), D.FRandRange(0, 360), 0), P + FVector(0, 0, H * .45), FVector(.035, .035, H / 100)); return true; }, false);
	Crowd(TEXT("Sphere"), FLinearColor(.16f, .15f, .13f), 260, [&](FRandomStream& D, FTransform& T) { const double S = 6 + FMath::Pow(D.FRand(), 4.f) * 90; const FVector P(D.FRandRange(-1800, 3600), D.FRandRange(-2400, 2400), S * .1); if (S > 14 && Way(P)) return false; T = FTransform(FRotator(D.FRandRange(-20, 20), D.FRandRange(0, 360), 0), P, FVector(S, S * .8, S * .6) / 100); return true; }, true);
	TArray<FVector4> Trees; for (int32 G = 0; G < 26; G++) { const FVector Mid(Look.FRandRange(900, 9000), Look.FRandRange(-6500, 6500), 0); for (int32 I = 0; I < 9; I++) { const FVector P = Mid + FVector(Look.FRandRange(-520, 520), Look.FRandRange(-520, 520), 0); if (FMath::Abs(P.Y) > 620 + P.X * .06) Trees.Add(FVector4(P, Look.FRandRange(500, 1150))); } }
	int32 At = 0; Crowd(TEXT("Cylinder"), FLinearColor(.07f, .05f, .035f), Trees.Num(), [&](FRandomStream&, FTransform& T) { const FVector4 V = Trees[At++]; T = FTransform(FRotator::ZeroRotator, FVector(V.X, V.Y, V.W * .22), FVector(.22, .22, V.W * .0045)); return true; }, true);
	for (int32 L = 0; L < 3; L++) { At = 0; Crowd(TEXT("Cone"), FLinearColor(.03f + L * .012f, .055f + L * .015f, .03f), Trees.Num(), [&](FRandomStream& D, FTransform& T) { const FVector4 V = Trees[At++]; const double W = V.W * (.0052 - L * .0012); T = FTransform(FRotator(D.FRandRange(-3, 3), D.FRandRange(0, 360), 0), FVector(V.X, V.Y, V.W * (.42 + L * .22)), FVector(W, W, V.W * .0048)); return true; }, true); }
	for (int32 Row = 0; Row < 3; Row++) Crowd(TEXT("Sphere"), FLinearColor(.06f + Row * .03f, .08f + Row * .035f, .07f + Row * .05f), 16, [&](FRandomStream& D, FTransform& T) { const double Far = 13000 + Row * 14000, H = 1500 + Row * 2600 + FMath::Square(D.FRand()) * (1800 + Row * 3200), A = D.FRandRange(-1.05, 1.05); T = FTransform(FRotator(0, D.FRandRange(0, 360), 0), FVector(FMath::Cos(A), FMath::Sin(A), 0) * Far - FVector(0, 0, H * .22), FVector(D.FRandRange(4200, 8800) * (1 + Row * .5), D.FRandRange(4200, 8800) * (1 + Row * .5), H * 2) / 100); return true; }, false);
	for (int32 I = 0; I < 5; I++) Shape(TEXT("Cylinder"), R, World(FireAt, 12 + I * 3), FVector(11, 11, 95), FLinearColor(.05f, .03f, .02f))->SetRelativeRotation(FRotator(82, I * 72, 0)); for (int32 I = 0; I < 9; I++) { const double A = I * TWO_PI / 9; Shape(TEXT("Sphere"), R, World(FireAt + FVector2D(FMath::Cos(A), FMath::Sin(A)) * .62, 8), FVector(28, 24, 20), FLinearColor(.12f, .11f, .10f)); }
}

AStarterGameMode::FFigure AStarterGameMode::Figure(FLinearColor Coat)
{
	FFigure F; const FLinearColor Dark = Coat * .55f; const auto Node = [&](USceneComponent* To, FVector At) { USceneComponent* N = NewObject<USceneComponent>(Stage); N->SetMobility(EComponentMobility::Movable); N->SetupAttachment(To); N->SetRelativeLocation(At); N->RegisterComponent(); return N; };
	F.Root = Node(Stage->GetRootComponent(), FVector::ZeroVector); Shape(TEXT("Cylinder"), F.Root, FVector(0, 0, 112), FVector(34, 44, 62), Coat); Shape(TEXT("Cone"), F.Root, FVector(0, 0, 74), FVector(50, 58, 70), Dark); Shape(TEXT("Sphere"), F.Root, FVector(4, 0, 160), FVector(24, 22, 28), FLinearColor(.42f, .27f, .19f));
	for (int32 I = 0; I < 2; I++) F.Legs[I] = Shape(TEXT("Cylinder"), F.Root, FVector(0, I ? 11 : -11, 40), FVector(15, 15, 80), Dark); F.Arm = Node(F.Root, FVector(0, 0, 122)); Shape(TEXT("Cylinder"), F.Arm, FVector(28, 12, -6), FVector(12, 12, 52), Coat)->SetRelativeRotation(FRotator(90, 0, 0)); Shape(TEXT("Cylinder"), F.Arm, FVector(102, 12, -4), FVector(5, 5, 118), FLinearColor(.25f, .17f, .10f))->SetRelativeRotation(FRotator(84, 0, 0)); return F;
}

void AStarterGameMode::BeginPlay()
{
	Super::BeginPlay(); const TCHAR* Line = FCommandLine::Get(); int32 Seed = 1; FParse::Value(Line, TEXT("Seed="), Seed); bBot = FParse::Param(Line, TEXT("Bot")); FParse::Value(Line, TEXT("Shot="), Shot); FParse::Value(Line, TEXT("FightLog="), LogFile); FParse::Value(Line, TEXT("Frames="), FramesFile); FParse::Value(Line, TEXT("Quit="), QuitAfter);
	FString Cam; if (FParse::Value(Line, TEXT("Cam="), Cam, false)) { TArray<FString> V; Cam.ParseIntoArray(V, TEXT(",")); if (V.Num() == 6) { FixedAt = FVector(FCString::Atod(*V[0]), FCString::Atod(*V[1]), FCString::Atod(*V[2])); FixedTurn = FRotator(FCString::Atod(*V[3]), FCString::Atod(*V[4]), 0); FixedFov = FCString::Atod(*V[5]); } }
	Rules = MakeUnique<FRules>(Seed); Stage = GetWorld()->SpawnActor<AActor>(); USceneComponent* Root = NewObject<USceneComponent>(Stage); Stage->SetRootComponent(Root); Root->RegisterComponent(); Land(); Figures.Add(Figure(FLinearColor(.33f, .30f, .24f))); for (int32 I = 0; I < FTune::Foes; I++) Figures.Add(Figure(FLinearColor(.24f, .07f, .045f)));
	for (int32 I = 0; I < 90; I++) { FBit B; B.Mesh = Shape(TEXT("Cube"), Root, FVector(0, 0, -500), FVector(2.2, 2.2, 2.2), FLinearColor(9, 3.4f, .8f), false); Bits.Add(B); }
	Camera = GetWorld()->SpawnActor<ACameraActor>(); Camera->GetCameraComponent()->bConstrainAspectRatio = false; FPostProcessSettings& P = Camera->GetCameraComponent()->PostProcessSettings; P.bOverride_AutoExposureMinBrightness = P.bOverride_AutoExposureMaxBrightness = P.bOverride_AutoExposureBias = true; P.AutoExposureMinBrightness = P.AutoExposureMaxBrightness = 1; P.AutoExposureBias = 1; if (APlayerController* C = GetWorld()->GetFirstPlayerController()) C->SetViewTarget(Camera);
	MakeSounds(); double At = 0; FParse::Value(Line, TEXT("At="), At); for (int32 I = 0; I < At * 60; I++) Rules->Advance(1. / 60, FRules::Bot); Rules->News.Reset(); Start = FPlatformTime::Seconds(); UE_LOG(LogTemp, Display, TEXT("Starter: seed %d, bot %d"), Seed, bBot);
}

FPress AStarterGameMode::Read()
{
	FPress I; APlayerController* C = GetWorld()->GetFirstPlayerController(); if (!C) return I; const auto Down = [&](const FKey& K) { return C->IsInputKeyDown(K) ? 1. : 0.; }; const auto Hit = [&](const FKey& A, const FKey& Pad) { if (C->WasInputKeyJustPressed(A)) { bPad = false; return true; } if (C->WasInputKeyJustPressed(Pad)) { bPad = true; return true; } return false; };
	I.Move = FVector2D(FMath::Max(Down(EKeys::D), Down(EKeys::Right)) - FMath::Max(Down(EKeys::A), Down(EKeys::Left)), FMath::Max(Down(EKeys::S), Down(EKeys::Down)) - FMath::Max(Down(EKeys::W), Down(EKeys::Up))); if (I.Move.Size() > 0) bPad = false; const FVector2D Stick(C->GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -C->GetInputAnalogKeyState(EKeys::Gamepad_LeftY)); if (Stick.Size() > .2) { I.Move = Stick; bPad = true; }
	I.bLight = Hit(EKeys::J, EKeys::Gamepad_FaceButton_Left) | Hit(EKeys::LeftMouseButton, EKeys::Gamepad_RightShoulder); I.bHeavy = Hit(EKeys::K, EKeys::Gamepad_FaceButton_Top) | Hit(EKeys::RightMouseButton, EKeys::Gamepad_RightTrigger); I.bDodge = Hit(EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Right); if (Hit(EKeys::Escape, EKeys::Gamepad_Special_Right)) bPause = !bPause; if (bPause && C->WasInputKeyJustPressed(EKeys::Q)) FGenericPlatformMisc::RequestExit(false); return I;
}

void AStarterGameMode::MakeSounds()		// click, body and weight, four versions each, made before the first blow. Made at the moment of the hit, they cost 40 ms and the picture stutters
{
	if (!GetWorld()->GetAudioDeviceRaw()) return; const double Kinds[][3] = { { 62, .26, .75 }, { 46, .42, 1 }, { 180, .10, .16 }, { 260, .14, .2 }, { 330, .14, .5 } };		// pitch, length, loudness: hit, heavy hit, swing, warning, warning from outside the picture
	for (const auto& K : Kinds) for (int32 V = 0; V < 4; V++)
	{
		TArray<uint8>& Out = Sounds.AddDefaulted_GetRef(); const int32 Count = Rate * K[1]; Out.SetNumUninitialized(Count * sizeof(int16)); int16* S = reinterpret_cast<int16*>(Out.GetData()); double Phase = 0, Soft = 0; const double Low = K[0] * Look.FRandRange(.92, 1.08);
		for (int32 I = 0; I < Count; I++) { const double T = double(I) / Rate, U = T / K[1]; Phase += TWO_PI * Low * (1 + 1.6 * FMath::Exp(-T * 30)) / Rate; Soft += (Look.FRandRange(-1., 1.) - Soft) * .22; S[I] = int16(FMath::Clamp((FMath::Sin(Phase) * .8 * FMath::Exp(-T * 14) + Soft * 1.1 * FMath::Exp(-T * 26) + Look.FRandRange(-1., 1.) * .5 * FMath::Exp(-T * 160)) * (1 - U) * K[2], -1., 1.) * 32000); }
	}
	for (int32 I = 0; I < 8; I++) { USoundWaveProcedural* W = NewObject<USoundWaveProcedural>(this); W->SetSampleRate(Rate); W->NumChannels = 1; W->Duration = INDEFINITELY_LOOPING_DURATION; W->SoundGroup = SOUNDGROUP_Default; W->bLooping = false; Voices.Add(W); if (UAudioComponent* C = UGameplayStatics::SpawnSound2D(this, W, 1, 1, 0, nullptr, true, false)) Keep.Add(C); }		// they play silence until something is queued
}

void AStarterGameMode::Noise(int32 Kind) { if (Voices.Num() == 0) return; const TArray<uint8>& S = Sounds[Kind * 4 + Look.RandRange(0, 3)]; Next = (Next + 1) % Voices.Num(); Voices[Next]->ResetAudio(); Voices[Next]->QueueAudio(S.GetData(), S.Num()); }

void AStarterGameMode::Answer(const FNews& N)
{
	const FVector At = World(N.At, 115); if (N.What == TEXT("hit"))
	{
		const FVector Way = World(FVector2D(FMath::Cos(N.Angle), FMath::Sin(N.Angle))).GetSafeNormal(); ShakeSpeed += Way * (N.bBig ? 260 : 150); int32 Left = N.bBig ? 22 : 12; for (FBit& B : Bits) if (B.Left <= 0 && Left-- > 0) { B.Left = Look.FRandRange(.18, .45); B.Speed = (Way + Look.VRand() * .6) * Look.FRandRange(180, 620); B.Mesh->SetRelativeLocation(At); }
		Noise(N.bBig || N.bPlayer ? 1 : 0);
	}
	else if (N.What == TEXT("swing")) Noise(2); else if (N.What == TEXT("warn")) Noise(N.bBig ? 4 : 3); if (N.What == TEXT("dodge")) Did[0]++; if (N.What == TEXT("swing") && N.bPlayer) Did[N.bBig ? 2 : 1]++;
}

void AStarterGameMode::Pose(FFigure& F, const FBody& B, double Dt, bool bMe)
{
	const FBlow* W = Rules->Blow; const double Wind = B.Do == EDo::Warn ? B.Time / FTune::Warn : B.Do == EDo::Attack && B.Time < W->Wind ? B.Time / W->Wind : 0, Act = B.Do == EDo::Strike ? B.Time / FTune::Strike : B.Do == EDo::Attack && B.Time >= W->Wind ? (B.Time - W->Wind) / W->Act : -1, Speed = B.Speed.Size(), Soft = 1 - FMath::Exp(-16 * Dt);
	const double Want = Act >= 0 ? FMath::Lerp(-120., 85., FMath::SmoothStep(0., 1., FMath::Min(Act, 1.))) : Wind > 0 ? FMath::Lerp(35., -120., FMath::SmoothStep(0., 1., FMath::Min(Wind * 1.4, 1.))) : 35; F.Swing = Act >= 0 ? Want : FMath::Lerp(F.Swing, Want, Soft); F.Step += Speed * Dt * 2.6; const double Stride = FMath::Sin(F.Step) * FMath::Min(Speed / 3, 1.) * 34;
	const double Tilt = B.Do == EDo::Dead ? 88 * FMath::SmoothStep(0., 1., FMath::Min(B.Time / .45, 1.)) : B.Do == EDo::Hurt ? 20 * FMath::Sin(FMath::Min(B.Time / .35, 1.) * PI) : B.Do == EDo::Dodge ? -34 * FMath::Sin(FMath::Min(B.Time / .4, 1.) * PI) : Act >= 0 ? -13 : Wind * 9 - FMath::Min(Speed, 5.) * 2.2; F.Lean = FMath::Lerp(F.Lean, Tilt, B.Do == EDo::Dead ? 1. : Soft);
	F.Root->SetRelativeLocationAndRotation(World(FMath::Lerp(B.Was, B.At, Rules->Part), B.Do == EDo::Dead ? 14 * FMath::Min(B.Time / .45, 1.) : B.Do == EDo::Dodge ? -26 * FMath::Sin(FMath::Min(B.Time / .4, 1.) * PI) : 0), FRotator(F.Lean, Yaw(B.Face), 0)); F.Arm->SetRelativeRotation(FRotator(Act < 0 ? Wind * 26 : -6, F.Swing, 0)); for (int32 I = 0; I < 2; I++) F.Legs[I]->SetRelativeLocationAndRotation(FVector((I ? 1 : -1) * Stride * .35, I ? 11 : -11, 40), FRotator((I ? 1 : -1) * Stride, 0, 0));
}

void AStarterGameMode::Tick(float Delta)
{
	Super::Tick(Delta); if (!Rules) return; const double Now = FPlatformTime::Seconds(), Dt = Delta; const FPress I = Read(); FPress Once = I; if (!bPause) Rules->Advance(Dt, [&](const FRules& R) { if (bBot) return FRules::Bot(R); const FPress This = Once; Once.bLight = Once.bHeavy = Once.bDodge = false; return This; });
	if (!FramesFile.IsEmpty()) { static double Before = Now; Frames.Add(FString::Printf(TEXT("%.6f,%.6f,%.3f"), Now, Dt, (Now - Before) * 1000)); Before = Now; }
	for (const FNews& N : Rules->News) Answer(N); Rules->News.Reset(); Pose(Figures[0], Rules->Player, Dt, true); for (int32 F = 0; F < Rules->Foes.Num(); F++) Pose(Figures[F + 1], Rules->Foes[F], Dt, false);
	const double T = Now - Start; Fire->SetIntensity(46 * (1 + .12 * FMath::Sin(T * 9.1) * FMath::Sin(T * 5.3) + Look.FRandRange(-.04, .04))); Fire->SetRelativeLocation(World(FireAt, 70) + FVector(FMath::Sin(T * 6.1), FMath::Sin(T * 7.7), FMath::Sin(T * 4.9)) * 4);		// the light moves too, that is what makes it fire
	int32 New = Look.FRand() < Dt * 42; for (FBit& B : Bits) { if (B.Left <= 0 && New-- > 0) { B.Left = Look.FRandRange(.5, 1.7); B.Speed = FVector(Look.FRandRange(-22, 22), Look.FRandRange(-10, 45), Look.FRandRange(90, 210)); B.Mesh->SetRelativeLocation(World(FireAt, 35) + FVector(Look.FRandRange(-24, 24), Look.FRandRange(-24, 24), 0)); } if (B.Left > 0) { B.Left -= Dt; if (B.Speed.Size() > 260) B.Speed.Z -= 900 * Dt; B.Mesh->AddRelativeLocation(B.Speed * Dt); B.Mesh->SetRelativeScale3D(FVector(FMath::Clamp(B.Left * 3, .15, 1.) * .03)); if (B.Left <= 0) B.Mesh->SetRelativeLocation(FVector(0, 0, -500)); } }
	for (int32 N = FMath::Max(1, FMath::CeilToInt(Dt * 240)), H = N; H > 0; H--) { ShakeSpeed += (Shake * -420 - ShakeSpeed * 26) * Dt / N; Shake += ShakeSpeed * Dt / N; }		// small steps, or it flies off the screen at a low frame rate
	const double Fov = FixedFov > 0 ? FixedFov : 58, Far = Rules->Wide / FMath::Tan(FMath::DegreesToRadians(29.)) * 96; const FRotator Turn = FixedFov > 0 ? FixedTurn : FRotator(-27, 0, 0); Camera->SetActorLocationAndRotation(FixedFov > 0 ? FixedAt : World(Rules->Look + FVector2D(0, Rules->Wide * .18), 130) - Turn.Vector() * Far + Shake, Turn); Camera->GetCameraComponent()->SetFieldOfView(Fov);
	const FBody& P = Rules->Player; const auto Near = [&](EDo What, double M) { return Rules->Foes.ContainsByPredicate([&](const FBody& F) { return (What == EDo::Free ? F.Do != EDo::Dead : F.Do == What) && (F.At - P.At).Size() < M; }); }; Hint = P.Do == EDo::Dead || bBot || FixedFov > 0 ? TEXT("") : Did[0] < 2 && Near(EDo::Warn, 2.6) ? (bPad ? TEXT("[B]  Dodge") : TEXT("[Space]  Dodge")) : Did[1] < 2 && Near(EDo::Free, 3.4) ? (bPad ? TEXT("[X]  Strike") : TEXT("[J]  Strike")) : Did[1] > 3 && Did[2] < 2 && Near(EDo::Open, 3) ? (bPad ? TEXT("[Y]  Heavy strike") : TEXT("[K]  Heavy strike")) : Rules->Time < 4 ? (bPad ? TEXT("[L]  Walk to the fire") : TEXT("[W A S D]  Walk to the fire")) : TEXT("");
	Drawn++; if (!Shot.IsEmpty()) { if (Drawn == 90) FScreenshotRequest::RequestScreenshot(Shot, false, false); if (Drawn > 95 && (FPaths::FileExists(Shot) || Drawn > 400)) { Shot.Reset(); FGenericPlatformMisc::RequestExit(false); } } if (QuitAfter > 0 && T > QuitAfter) { QuitAfter = 0; FGenericPlatformMisc::RequestExit(false); }
}

void AStarterGameMode::EndPlay(const EEndPlayReason::Type Why) { if (Rules && !LogFile.IsEmpty()) FFileHelper::SaveStringArrayToFile(Rules->Log, *LogFile); if (!FramesFile.IsEmpty()) { Frames.Insert(TEXT("real,game,ms"), 0); FFileHelper::SaveStringArrayToFile(Frames, *FramesFile); } Super::EndPlay(Why); }

void AStarterHUD::DrawHUD()
{
	Super::DrawHUD(); const AStarterGameMode* M = GetWorld()->GetAuthGameMode<AStarterGameMode>(); if (!M || !M->Rules || !Canvas) return; const float U = Canvas->ClipY / 1080; for (int32 I = 0; I < FTune::Health; I++) DrawRect(I < M->Rules->Player.Health ? FLinearColor(.85f, .8f, .68f) : FLinearColor(1, 1, 1, .12f), (54 + I * 42) * U, Canvas->ClipY - 90 * U, 34 * U, 18 * U);
	const auto Words = [&](const FString& T, float Y, float Size) { float W, H; GetTextSize(T, W, H, GEngine->GetLargeFont(), Size * U); DrawRect(FLinearColor(0, 0, 0, .5f), (Canvas->ClipX - W) / 2 - 18 * U, Y * Canvas->ClipY - 8 * U, W + 36 * U, H + 16 * U); DrawText(T, FLinearColor(.93f, .9f, .82f), (Canvas->ClipX - W) / 2, Y * Canvas->ClipY, GEngine->GetLargeFont(), Size * U); }; if (!M->Hint.IsEmpty()) Words(M->Hint, .76f, 2.1f); if (M->Rules->Player.Do == EDo::Dead) Words(TEXT("Again"), .45f, 3); if (M->bPause) Words(M->bPad ? TEXT("Paused.  [Menu] goes on") : TEXT("Paused.  [Esc] goes on, [Q] ends the game"), .45f, 2);
}
