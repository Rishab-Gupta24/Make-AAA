#pragma once
#include "CoreMinimal.h"

// The rules of the fight without the engine's world: metres, seconds, fixed steps, one seed. So they can be tested in a second (Tests.cpp),
// and give the same result at any frame rate. x is right, y is towards the camera. All numbers to tune are at the top.
struct FTune
{
	static constexpr double Step = 1. / 60, Reach = 1.7, Door = 13, Walk = 4.4, Ring = 3.3, Apart = 1.5, Warn = .65, Strike = .12, Open = .75, Between = .55, Buffer = .2;
	static constexpr int32 Tickets = 2, Health = 6, Foes = 4;
};
struct FBlow { double Wind, Act, Rest, Stop, Push; int32 Hurt; };
static constexpr FBlow LightBlow{ .20, .10, .32, .05, .5, 1 }, HeavyBlow{ .46, .12, .50, .11, 1.1, 2 };

enum class EDo : uint8 { Free, Attack, Dodge, Hurt, Dead, Wait, Come, Warn, Strike, Open };
struct FBody
{
	FVector2D At, Was, Speed = FVector2D::ZeroVector, Way = FVector2D::ZeroVector; double Face = 0, Time = 0, Rest = 0; EDo Do = EDo::Wait; int32 Health = 3, Id = 0, Side = 1; bool bDone = false;
	void Set(EDo What) { Do = What; Time = 0; } bool Busy() const { return Do == EDo::Come || Do == EDo::Warn || Do == EDo::Strike; }
};
struct FPress { FVector2D Move = FVector2D::ZeroVector; bool bLight = false, bHeavy = false, bDodge = false; };
struct FNews { FName What; FVector2D At; double Angle = 0; bool bBig = false, bPlayer = false; };

class FRules
{
public:
	FBody Player; TArray<FBody> Foes; TArray<FNews> News; TArray<FString> Log; FVector2D Look; double Wide = 6, Time = 0, Part = 1; int32 Wins = 0, Deaths = 0; const FBlow* Blow = nullptr;

	explicit FRules(int32 Seed = 1) : Dice(Seed) { Born(); Wave(); Look = Player.At; }

	void Advance(double Dt, TFunctionRef<FPress(const FRules&)> Decide)
	{
		Debt = FMath::Min(Debt + Dt, .1); while (Debt > 1e-6) { Debt -= FTune::Step; Step(Decide(*this)); } Part = FMath::Clamp(1 + Debt / FTune::Step, 0., 1.);
	}
	bool Sees(const FVector2D& P) const { return FMath::Abs(P.X - Look.X) < Wide * .96 && FMath::Abs(P.Y - Look.Y) < Wide * .9; }

	// Plays with the same buttons as a person
	static FPress Bot(const FRules& R)
	{
		FPress I; const FBody* Near = nullptr; for (const FBody& F : R.Foes) if (F.Do != EDo::Dead && (!Near || (F.At - R.Player.At).Size() < (Near->At - R.Player.At).Size())) Near = &F; if (!Near || R.Player.Do == EDo::Dead) return I;
		const FVector2D To = Near->At - R.Player.At; const double D = To.Size(); I.Move = To / FMath::Max(D, .01);
		for (const FBody& F : R.Foes) if (F.Do == EDo::Warn && F.Time > FTune::Warn - .08 && (F.At - R.Player.At).Size() < 2.2 && F.Id % 3) { I.Move *= -1; I.bDodge = true; return I; }
		if (D < 2.3) { I.bLight = R.Steps % 9 == 0; I.bHeavy = Near->Do == EDo::Open && R.Steps % 40 == 0; } return I;
	}

private:
	FRandomStream Dice; double Debt = 0, Slow = 0, SinceStart = 9, Empty = 0, HeldFor = 0; int32 Steps = 0, Held = 0; TSet<int32> Struck; int32 Aim = -1; bool bAway = true;

	static double Turn(double A, double B) { return FMath::UnwindRadians(B - A); } static FVector2D Dir(double A) { return FVector2D(FMath::Cos(A), FMath::Sin(A)); } static double Angle(const FVector2D& V) { return FMath::Atan2(V.Y, V.X); }
	void Write(const TCHAR* E, const FString& More = FString()) { Log.Add(FString::Printf(TEXT("{\"e\":\"%s\",\"t\":%.3f%s}"), E, Time, *More)); } void Tell(const TCHAR* What, const FVector2D& At, double A = 0, bool bBig = false, bool bPlayer = false) { News.Add({ What, At, A, bBig, bPlayer }); }
	void Born() { Player = FBody(); Player.At = Player.Was = FVector2D(0, FTune::Door); Player.Face = -UE_DOUBLE_HALF_PI; Player.Health = FTune::Health; Player.Set(EDo::Free); bAway = true; }
	void Wave() { Foes.Reset(); Empty = 0; for (int32 I = 0; I < FTune::Foes; I++) { FBody F; F.At = F.Was = Dir(-UE_DOUBLE_HALF_PI + (I - 1.5) * .7) * 5; F.Face = UE_DOUBLE_HALF_PI; F.Rest = .6 + I * .35; F.Side = I % 2 ? 1 : -1; F.Id = I + 1 + Wins * FTune::Foes; Foes.Add(F); } }
	static void Glide(FBody& B, const FVector2D& Want, double Dt, double Quick) { B.Speed += (Want - B.Speed) * (1 - FMath::Exp(-Quick * Dt)); B.At += B.Speed * Dt; }

	void Step(FPress I)
	{
		Steps++; Time = Steps * FTune::Step; Player.Was = Player.At; for (FBody& F : Foes) F.Was = F.At;
		double Dt = FTune::Step; if (Slow > 0) { Slow -= FTune::Step; Dt *= .1; }		// a hit is a short, deep slow-down, never a dead stop
		if (I.bLight) { Held = 1; HeldFor = 0; } if (I.bHeavy) { Held = 2; HeldFor = 0; } if (I.bDodge) { Held = 3; HeldFor = 0; } if (Held && (HeldFor += FTune::Step) > FTune::Buffer) Held = 0;
		if (I.Move.Size() > 1) I.Move.Normalize(); SinceStart += Dt; Me(I, Dt); for (FBody& F : Foes) Foe(F, Dt); Spread(); Camera(Dt); if (Steps % 6 == 0) Watch();
		if (!Foes.ContainsByPredicate([](const FBody& F) { return F.Do != EDo::Dead; }) && (Empty += FTune::Step) > 2.5) { Wins++; Write(TEXT("win")); Wave(); }
	}
	void Me(const FPress& I, double Dt)
	{
		FBody& P = Player; P.Time += Dt; const bool bMoves = I.Move.Size() > .1;
		if (P.Do == EDo::Dead) { if (P.Time > 1.4) { Born(); Wave(); Look = P.At; Write(TEXT("control")); } return; }
		if (bAway && Foes.ContainsByPredicate([&](const FBody& F) { return F.Do != EDo::Dead && (F.At - P.At).Size() < 4; })) { bAway = false; Write(TEXT("fight")); }
		if (P.Do == EDo::Hurt) { Glide(P, FVector2D::ZeroVector, Dt, 8); if (P.Time > .32) P.Set(EDo::Free); return; }
		if (P.Do == EDo::Dodge) { P.At += P.Way * 8.2 * Dt; if (P.Time > .4) { P.Set(EDo::Free); P.Speed = P.Way * 2; } return; }
		if (P.Do == EDo::Attack)
		{
			const FBody* T = Foes.FindByPredicate([&](const FBody& F) { return F.Id == Aim; }); const double After = P.Time - Blow->Wind - Blow->Act;
			if (T && P.Time < Blow->Wind * .7) P.Face += Turn(P.Face, Angle(T->At - P.At)) * (1 - FMath::Exp(-22 * Dt));
			if (After < 0) P.At += Dir(P.Face) * (T ? FMath::Clamp(((T->At - P.At).Size() - 1.15) * 11, 0., 5.5) : 1.2) * Dt;
			if (P.Time >= Blow->Wind && After < 0) for (FBody& F : Foes) if (F.Do != EDo::Dead && !Struck.Contains(F.Id) && (F.At - P.At).Size() < FTune::Reach + (Blow == &HeavyBlow ? .2 : 0) && FMath::Abs(Turn(P.Face, Angle(F.At - P.At))) < 1.05) { Struck.Add(F.Id); Hit(F); }
			if (After > 0) { if (Held == 3 && After > Blow->Rest * .25) Dodge(I); else if (Held && Held != 3 && After > Blow->Rest * .42) Swing(I); else if (After > Blow->Rest || (After > Blow->Rest * .7 && bMoves)) P.Set(EDo::Free); }
			P.Speed = FVector2D::ZeroVector; return;
		}
		if (Held == 3) { Dodge(I); return; } if (Held) { Swing(I); return; } Glide(P, I.Move * FTune::Walk, Dt, 14); if (bMoves) P.Face += Turn(P.Face, Angle(I.Move)) * (1 - FMath::Exp(-14 * Dt));
	}
	void Dodge(const FPress& I) { Held = 0; Player.Way = I.Move.Size() > .1 ? I.Move.GetSafeNormal() : -Dir(Player.Face); Player.Set(EDo::Dodge); Write(TEXT("dodge")); Tell(TEXT("dodge"), Player.At); }
	void Swing(const FPress& I)
	{
		const double Way = I.Move.Size() > .1 ? Angle(I.Move) : Player.Face; double Least = 1e9; Aim = -1; for (const FBody& F : Foes) { const FVector2D To = F.At - Player.At; const double D = To.Size(), A = FMath::Abs(Turn(Way, Angle(To))); if (F.Do == EDo::Dead || D > 3 || (A > 1.5 && D > 1.9)) continue; if (D + A * .9 < Least) { Least = D + A * .9; Aim = F.Id; } }
		Blow = Held == 2 ? &HeavyBlow : &LightBlow; Held = 0; Struck.Reset(); Player.Set(EDo::Attack); Write(TEXT("swing")); Tell(TEXT("swing"), Player.At, 0, Blow == &HeavyBlow, true);
	}
	void Hit(FBody& F)
	{
		const double A = Angle(F.At - Player.At); F.Health -= Blow->Hurt; const bool bDead = F.Health <= 0; const double Stop = Blow->Stop * (bDead ? 1.5 : 1); Slow = FMath::Max(Slow, Stop); F.Speed = Dir(A) * Blow->Push * 8;
		Write(TEXT("hit"), FString::Printf(TEXT(",\"by\":\"player\",\"on\":\"e%d\",\"stop\":%.3f,\"react\":true"), F.Id, Stop)); Tell(TEXT("hit"), F.At, A, Blow == &HeavyBlow || bDead);
		if (bDead) F.Set(EDo::Dead); else if (Blow == &HeavyBlow || !(F.Do == EDo::Strike || (F.Do == EDo::Warn && F.Time > FTune::Warn * .5))) { F.Set(EDo::Hurt); F.Rest = FMath::Max(F.Rest, .4); }		// late in its attack only a heavy blow stops it
	}
	void Foe(FBody& F, double Dt)
	{
		const FVector2D To = Player.At - F.At, Zero = FVector2D::ZeroVector; const double D = FMath::Max(To.Size(), .01), A = Angle(To); const bool bGone = Player.Do == EDo::Dead; F.Time += Dt;
		switch (F.Do)
		{
		case EDo::Dead: Glide(F, Zero, Dt, 7); return;
		case EDo::Hurt: Glide(F, Zero, Dt, 9); if (F.Time > .45) F.Set(EDo::Wait); return;
		case EDo::Warn: if (F.Time < FTune::Warn * .7) F.Face += Turn(F.Face, A) * (1 - FMath::Exp(-9 * Dt)); Glide(F, D > 1.4 ? Dir(F.Face) * 1.6 : Zero, Dt, 10); if (F.Time >= FTune::Warn) { F.Set(EDo::Strike); F.bDone = false; Tell(TEXT("swing"), F.At); } return;		// turns, then locks
		case EDo::Strike:
			if (!F.bDone && !bGone && D < FTune::Reach && FMath::Abs(Turn(F.Face, A)) < .95)
			{
				F.bDone = true; if (Player.Do == EDo::Dodge && Player.Time > .05 && Player.Time < .28) Write(TEXT("dodged"));
				else { Slow = FMath::Max(Slow, .07); Write(TEXT("hit"), FString::Printf(TEXT(",\"by\":\"e%d\",\"on\":\"player\",\"stop\":0.07,\"react\":true"), F.Id)); Tell(TEXT("hit"), Player.At, A, false, true); Player.Speed = Dir(A) * 3; if (--Player.Health <= 0) { Player.Set(EDo::Dead); Deaths++; Write(TEXT("death")); Tell(TEXT("death"), Player.At); } else Player.Set(EDo::Hurt); }
			}
			Glide(F, Zero, Dt, 12); if (F.Time > FTune::Strike) F.Set(EDo::Open); return;
		case EDo::Open: Glide(F, Zero, Dt, 12); if (F.Time > FTune::Open) { F.Set(EDo::Wait); F.Rest = .9 + Dice.FRand() * 1.3; } return;
		default: break;
		}
		F.Face += Turn(F.Face, A) * (1 - FMath::Exp(-8 * Dt)); if (bGone || D > 14) { Glide(F, Zero, Dt, 6); F.Do = EDo::Wait; return; }
		if (F.Do == EDo::Come)
		{
			if (D < 1.55) { F.Set(EDo::Warn); const bool bSeen = Sees(F.At); Write(TEXT("windup"), FString::Printf(TEXT(",\"who\":\"e%d\",\"lands\":%.2f,\"seen\":%s,\"cue\":%s"), F.Id, FTune::Warn, bSeen ? TEXT("true") : TEXT("false"), bSeen ? TEXT("false") : TEXT("true"))); Tell(TEXT("warn"), F.At, 0, !bSeen); }
			else if (F.Time > 2.5) { F.Set(EDo::Wait); F.Rest = .4; } else Glide(F, Dir(A) * 3.7, Dt, 9); return;
		}
		int32 Busy = 0; for (const FBody& O : Foes) Busy += O.Busy(); F.Rest -= Dt; if (F.Rest <= 0 && Busy < FTune::Tickets && SinceStart > FTune::Between && D < 7) { SinceStart = 0; F.Set(EDo::Come); return; }
		if (Dice.FRand() < Dt * .4) F.Side *= -1; const double Off = FMath::Clamp((D - FTune::Ring) / .7, -1., 1.); Glide(F, (Dir(A) * Off + FVector2D(-FMath::Sin(A), FMath::Cos(A)) * .55 * F.Side) * (D < 2.4 ? 3.8 : 2.2), Dt, 6);		// keeps its distance and walks round
	}
	void Spread() { for (FBody& F : Foes) { if (F.Do == EDo::Dead) continue; for (const FBody& O : Foes) { const FVector2D V = F.At - O.At; const double D = V.Size(); if (O.Id != F.Id && O.Do != EDo::Dead && D < FTune::Apart && D > .01) F.At += V / D * (FTune::Apart - D) * .06; } const FVector2D V = F.At - Player.At; const double D = V.Size(); if (D < .8 && D > .01 && Player.Do != EDo::Dead) F.At += V / D * (.8 - D); } }
	void Camera(double Dt)		// pulls back until everybody near fits, leans to the group. Out fast, in slowly
	{
		FVector2D Middle = FVector2D::ZeroVector; int32 N = 0; for (const FBody& F : Foes) if (F.Do != EDo::Dead && (F.At - Player.At).Size() < 9) { Middle += F.At; N++; } FVector2D To = Player.At; double W = 4.6; if (N) { To += (Middle / N - Player.At) * .4; W = 5.2; for (const FBody& F : Foes) if (F.Do != EDo::Dead && (F.At - Player.At).Size() < 9) W = FMath::Max(W, FMath::Max(FMath::Abs(F.At.X - To.X) + 1.2, (FMath::Abs(F.At.Y - To.Y) + 1.2) * 1.1)); W = FMath::Min(W, 10.); }
		Look += (To - Look) * (1 - FMath::Exp(-5 * Dt)); Wide += (W - Wide) * (1 - FMath::Exp(-(W > Wide ? 6 : 1.5) * Dt));
	}
	void Watch() { if (Player.Do == EDo::Dead) return; TArray<FString> E; for (const FBody& F : Foes) if (F.Do != EDo::Dead) E.Add(FString::Printf(TEXT("{\"id\":\"e%d\",\"m\":%.2f,\"seen\":%s,\"busy\":%s,\"waits\":%s}"), F.Id, (F.At - Player.At).Size(), Sees(F.At) ? TEXT("true") : TEXT("false"), F.Busy() ? TEXT("true") : TEXT("false"), F.Do == EDo::Wait ? TEXT("true") : TEXT("false"))); if (E.Num()) Write(TEXT("look"), TEXT(",\"enemies\":[") + FString::Join(E, TEXT(",")) + TEXT("]")); }
};
