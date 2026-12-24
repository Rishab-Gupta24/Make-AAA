#pragma once
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "Rules.h"
#include "StarterGame.generated.h"

// The picture, the sound and the buttons. The rules are in Rules.h. No asset files: everything is made from the engine's own shapes while the game starts.
// Options:  -Bot   -Seed=3   -At=8 begins after 8 seconds   -Quit=60 ends after 60   -FightLog=file.jsonl   -Frames=file.csv
//           -Shot=file.png takes one picture and ends   -Cam=x,y,z,pitch,yaw,fov a fixed camera, in centimetres and degrees
UCLASS()
class AStarterGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AStarterGameMode(); virtual void BeginPlay() override; virtual void Tick(float Dt) override; virtual void EndPlay(const EEndPlayReason::Type Why) override;
	TUniquePtr<FRules> Rules; bool bPad = false, bPause = false; FString Hint;
private:
	struct FFigure { TObjectPtr<class USceneComponent> Root, Arm; TObjectPtr<class UStaticMeshComponent> Legs[2]; double Step = 0, Swing = .6, Lean = 0; };
	struct FBit { TObjectPtr<class UStaticMeshComponent> Mesh; FVector Speed = FVector::ZeroVector; double Left = 0; };
	class UStaticMeshComponent* Shape(const TCHAR* Kind, USceneComponent* To, FVector At, FVector Size, FLinearColor Colour, bool bShadow = true); void Crowd(const TCHAR* Kind, FLinearColor Colour, int32 Count, TFunctionRef<bool(FRandomStream&, FTransform&)> Place, bool bShadow);
	void Land(); FFigure Figure(FLinearColor Coat); void Pose(FFigure& Fig, const FBody& B, double Dt, bool bMe); FPress Read(); void Answer(const FNews& N); void MakeSounds(); void Noise(int32 Kind);
	UPROPERTY() TObjectPtr<AActor> Stage; UPROPERTY() TObjectPtr<class ACameraActor> Camera; UPROPERTY() TObjectPtr<class UPointLightComponent> Fire; UPROPERTY() TArray<TObjectPtr<UObject>> Keep;
	UPROPERTY() TArray<TObjectPtr<class USoundWaveProcedural>> Voices; TArray<TArray<uint8>> Sounds; static constexpr int32 Rate = 24000; int32 Next = 0;
	TArray<FFigure> Figures; TArray<FBit> Bits; FVector Shake = FVector::ZeroVector, ShakeSpeed = FVector::ZeroVector; FRandomStream Look{ 7 }; TArray<FString> Frames; FString Shot, LogFile, FramesFile; double Start = 0, QuitAfter = 0, FixedFov = 0; FVector FixedAt; FRotator FixedTurn; bool bBot = false; int32 Drawn = 0, Did[3] = {};
};

UCLASS()
class AStarterHUD : public AHUD { GENERATED_BODY() public: virtual void DrawHUD() override; };
