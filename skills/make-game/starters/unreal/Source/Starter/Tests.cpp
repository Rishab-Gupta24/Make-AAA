#include "Rules.h"
#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS
// UnrealEditor-Cmd <project> -ExecCmds="Automation RunTests Starter; Quit" -unattended -nullrhi -nosound
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FStarterRulesTest, "Starter.Rules", EAutomationTestFlags::EditorContext | EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)
bool FStarterRulesTest::RunTest(const FString&)
{
	const auto Play = [](int32 Fps, double Seconds, TFunctionRef<FPress(const FRules&)> Who) { FRules R(3); for (int32 I = 0; I < Seconds * Fps; I++) R.Advance(1. / Fps, Who); return R; }; const FRules A = Play(60, 60, FRules::Bot);
	TestTrue(TEXT("R1 it can be won"), A.Wins > 0);
	const FRules Idle = Play(60, 60, [](const FRules& R) { FPress I; if (R.Player.At.Y > 3) I.Move.Y = -1; return I; }); TestTrue(TEXT("R2 who only stands there loses"), Idle.Deaths > 0);
	TestTrue(TEXT("R3 after losing it goes on"), Idle.Log.ContainsByPredicate([](const FString& L) { return L.Contains(TEXT("\"control\"")); }));
	TestTrue(TEXT("R4 the same fight at 30, 60 and 120"), Play(30, 30, FRules::Bot).Log == Play(60, 30, FRules::Bot).Log && Play(120, 30, FRules::Bot).Log == Play(60, 30, FRules::Bot).Log);
	int32 Most = 0; for (const FString& L : A.Log) if (L.Contains(TEXT("\"look\""))) { int32 N = 0, At = 0; while ((At = L.Find(TEXT("\"busy\":true"), ESearchCase::CaseSensitive, ESearchDir::FromStart, At)) != INDEX_NONE) { N++; At++; } Most = FMath::Max(Most, N); } TestTrue(TEXT("R5 never more attackers than tickets"), Most > 0 && Most <= FTune::Tickets);
	return true;
}
#endif
