#include "StarterCharacter.h"
#include "Furniture.h"
#include "StarterFile.h"
#include "StarterInterface.h"
#include "GardenMode.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "UnrealClient.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "ShaderCompiler.h"
#include "HAL/IConsoleManager.h"
using namespace Zend::Starter;
void AStarterCharacter::Check(bool Condition,const TCHAR* Name) {
    ++TestChecks;
    if(Condition){UE_LOG(LogTemp,Display,TEXT("Starter PASS: %s"),Name);}
    else {++TestFailures;UE_LOG(LogTemp,Error,TEXT("Starter FAIL: %s"),Name);}
}
void AStarterCharacter::TestShot(const TCHAR* Name,FVector At,FVector Subject) {
    GetCharacterMovement()->StopMovementImmediately();GetCharacterMovement()->DisableMovement();
    SetActorLocation(At-FVector(0,0,74));if(auto* PC=Cast<APlayerController>(GetController()))PC->SetControlRotation((Subject-At).Rotation());
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendBotanyCheck"))){
        UE_LOG(LogTemp,Display,TEXT("Botany camera %s | %s -> %s | %.1f"),Name,*At.ToString(),*Subject.ToString(),Eye->FieldOfView);
        ReviewLast=0;ReviewTimes.Reset();
    }
    TestPendingShot=TestFolder/(FString(Name)+TEXT(".png"));TestTicks=0;TestTime=0;Reach=false;
}
void AStarterCharacter::TestTick(float Delta) {
    auto OccupiedForm=[this](const FString& Base){
        const FString Other=Base+TEXT("Crown");
        auto* Alternate=Batches.FindRef(Other+TEXT("Leaf"));
        return Alternate&&Alternate->GetInstanceCount()>0?Other:Base;
    };
    TestTime+=Delta;
    if(Growth.Advance(Delta))RenderPlants();
    auto Next=[&](){++TestStep;TestTime=0;};
    auto Place=[&](FVector At){GetCharacterMovement()->StopMovementImmediately();SetActorLocation(At);GetCharacterMovement()->SetMovementMode(MOVE_Walking);};
    auto Do=[&](int T,float X,float Y){SetTool(T);if(T==3)Precision=false;Target=FVector(X,Y,Garden.Height(X,Y));Reach=true;const bool Did=Action();if(Did)Changed();return Did;};
    if(Elapsed>600){Check(false,TEXT("Runtime timeout"));FPlatformMisc::RequestExit(false);return;}
    if(!TestPendingShot.IsEmpty()) {
        if(Garden.Current.Home&&!Menu&&!Quiet){
            Aim();ShowCursor();
        }
#if WITH_EDITOR
        if(GShaderCompilingManager && GShaderCompilingManager->IsCompiling()){
            // The three-second camera warm-up runs again after shader work.
            // Do not count that whole interval as one slow frame.
            if(ReviewLast>0)UE_LOG(LogTemp,Display,TEXT("Botany warm-up restarted after %d samples"),ReviewTimes.Num());
            ReviewLast=0;
            ReviewTimes.Reset();
            TestTime=0;
            return;
        }
#endif
        if(FParse::Param(FCommandLine::Get(),TEXT("ZendBotanyCheck"))&&!TestTicks){
            if(TestStep<=4){
                if(TestTime<3)return;
                const double Now=FPlatformTime::Seconds();
                if(ReviewLast>0){
                    if(GFrameCounter!=ReviewFrame+1)Check(false,TEXT("Botany sample skipped a frame"));
                    ReviewTimes.Add((Now-ReviewLast)*1000.);
                }
                ReviewFrame=GFrameCounter;
                ReviewLast=Now;
                if(ReviewTimes.Num()<180)return;
                ReviewTimes.Sort();
                double Sum=0;for(double Millis:ReviewTimes)Sum+=Millis;
                UE_LOG(LogTemp,Display,TEXT("Botany timing %d | %d frames | %.3f mean | %.3f median | %.3f p95"),
                    TestStep,ReviewTimes.Num(),Sum/ReviewTimes.Num(),ReviewTimes[89],ReviewTimes[170]);
            }
        }
        const bool Fast=!Garden.Current.Home&&(TestPendingShot.Contains(TEXT("/BarkFilm"))||TestPendingShot.Contains(TEXT("/Summit"))||TestPendingShot.Contains(TEXT("/Study"))||TestPendingShot.Contains(TEXT("/Walk"))||TestPendingShot.Contains(TEXT("/Stream"))||TestPendingShot.Contains(TEXT("/Harvest"))||TestPendingShot.Contains(TEXT("/Terrace"))||TestPendingShot.Contains(TEXT("/Branch"))||TestPendingShot.Contains(TEXT("/Gear"))||TestPendingShot.Contains(TEXT("/Snip")))&&TestStep>1;
        if(TestTime<(Fast?.035f:TestPendingShot.Contains(TEXT("/Hands"))&&!TestPendingShot.EndsWith(TEXT("Hands000.png"))?.054f:TestPendingShot.Contains(TEXT("/Shop"))?.61f:TestPendingShot.Contains(TEXT("WindFrame"))?.09f:TestPendingShot.Contains(TEXT("WrenFlight"))?.20f:TestPendingShot.Contains(TEXT("HomeBed"))?.36f:TestPendingShot.Contains(TEXT("Sweep"))?.18f:2.f))return;
        if(!TestTicks){FScreenshotRequest::RequestScreenshot(TestPendingShot,true,false);TestTicks=1;return;}
        if(IFileManager::Get().FileSize(*TestPendingShot)>1000){++TestScreens;TestPendingShot.Empty();TestTime=0;return;}
        if(TestTime>15){Check(false,TEXT("Screenshot written"));TestPendingShot.Empty();TestTime=0;}
        return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendHomeTest"))){
        if(GetWorld()->URL.HasOption(TEXT("Home"))&&TestStep>0){Aim();ReadInput(Delta);}
        if(TestTime<.16f)return;
        auto& S=Garden.Current;
        if(Travelling){
            if(TestTime>30){Check(false,TEXT("Travel timeout"));FPlatformMisc::RequestExit(false);}
            return;
        }
        if(GetWorld()->URL.HasOption(TEXT("Collection"))){
            Check(!S.Home&&S.Arboretum&&TerrainColliders.Num()==16,TEXT("Visit labelled collection"));
            MenuAction(TEXT("garden"));return;
        }
        if(GetWorld()->URL.HasOption(TEXT("Home"))){
            auto* PC=Cast<APlayerController>(GetController());
            auto Press=[&](FKey K,bool Down){
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down?IE_Pressed:IE_Released,Down?1.f:0.f));
            };
            switch(TestStep){
            case 0:
                Check(S.Home&&S.Walk.Shared&&S.Walk.Shaped&&!S.Walk.Hints&&Garden.OnPath(550,-365)&&
                    IFileManager::Get().FileExists(*(TestFolder/TEXT("Starter.plot"))),TEXT("Travel home keeps both saves"));
                Place({2260,470,92});PC->SetControlRotation(FRotator(-38,0,0));
                Press(EKeys::Nine,true);break;
            case 1:
                Check(Tool==8&&Finish==GroundPlan::Soil,TEXT("9 selects soil at home"));
                Press(EKeys::Nine,false);Press(EKeys::R,true);Press(EKeys::RightBracket,true);break;
            case 2:
                Check(Finish==GroundPlan::Gravel&&BrushRadius==75,TEXT("Switch surface and widen brush"));
                Press(EKeys::R,false);Press(EKeys::RightBracket,false);Press(EKeys::LeftMouseButton,true);break;
            case 3:
                UE_LOG(LogTemp,Display,TEXT("Brush at %s, reach %d, held %d, stroke %d, history %d"),*Target.ToString(),int(Reach),int(PC->IsInputKeyDown(EKeys::LeftMouseButton)),int(Stroke),int(Garden.History.size()));
                Check(Reach&&Garden.OnPath(Target.X,Target.Y),TEXT("Hold mouse to draw gravel on open lawn"));
                PC->SetControlRotation(FRotator(-38,26,0));break;
            case 4:
                Check(Reach&&Garden.OnPath(Target.X,Target.Y)&&Garden.History.size()==1,TEXT("Continuous drag keeps one history entry"));
                Press(EKeys::LeftMouseButton,false);Press(EKeys::Z,true);break;
            case 5:
                Check(Garden.History.empty()&&!Garden.OnPath(Target.X,Target.Y),TEXT("Z clears entire brush stroke"));
                Press(EKeys::Z,false);Press(EKeys::Four,true);break;
            default:
                Check(Tool==3&&Precision,TEXT("4 equips single branch mode"));
                FPlatformMisc::RequestExit(false);return;
            }
            Next();return;
        }
        const FVector Entry(-765,-192,164),Spot(-380,-192,1.6);
        auto View=[&](const TCHAR* Name,FVector At,FVector Subject){
            TestShot(Name,At,Subject);Eye->SetWorldRotation((Subject-At).Rotation());
            Carry(.24f);Carry(.24f);Next();
        };
        if(!TestStep){
            Check(S.Home&&TerrainColliders.IsEmpty()&&BedTiles.Num()>0,TEXT("Home replaces practice plots with painted soil"));
            View(TEXT("Arrival"),Entry,Spot);
            return;
        }
        MessageTime=0;
        if(TestStep==1){
            Aim();
            Check(Reach&&FVector::Dist2D(Target,Spot)<12&&Action(),TEXT("Plant from the opening view"));
            Changed();SetTool(2);MessageTime=0;
            View(TEXT("Water"),Entry,Spot);return;
        }
        if(TestStep==2){
            Check(Do(2,Spot.X,Spot.Y),TEXT("Water the marked plant"));
            Garden.Morning();Changed();SetTool(4);MessageTime=0;
            Check(Garden.Ready(S.Plants.back()),TEXT("Watered flower blooms next morning"));
            View(TEXT("FirstFlower"),Entry,Spot);return;
        }
        if(TestStep==3){
            Check(Do(4,Spot.X,Spot.Y)&&Garden.WelcomeOrder(),TEXT("Gather for Jun"));
            OpenMenu(2);View(TEXT("ForJun"),Entry,Spot);return;
        }
        if(TestStep==4){
            MenuAction(TEXT("share"));OpenMenu();
            Check(S.Walk.Shared&&S.Coins==92,TEXT("Share one bloom in Orders"));
            SetTool(8);
            auto PaintCurve=[&](){
                bool First=true;
                for(FVector D:{FVector(590,-480,0),FVector(715,-470,0),FVector(807,-411,0),FVector(850,-300,0)}){
                    Target=D;Reach=true;Check(Action(First),TEXT("Brush follows a curved drag"));First=false;
                }
                Changed();
            };
            const auto Old=S.Ground;
            PaintCurve();
            Check(Garden.Undo()&&Old==S.Ground,TEXT("One undo restores all tiles of a stroke"));
            Changed();PaintCurve();
            Finish=GroundPlan::Gravel;Target=FVector(550,-365,0);Reach=true;
            Check(Action(),TEXT("Gravel dab"));Target=FVector(673,-304,0);
            Check(Action(false),TEXT("Gravel stroke"));Changed();
            View(TEXT("Freeform"),FVector(421,-214,337),FVector(674,-326,0));return;
        }
        if(TestStep==5){
            Seed=306;
            Check(Do(1,715,-470)&&S.Walk.Filled&&!FormKeys[Looks[306].Parent*3].IsEmpty(),TEXT("Plant new variety in curved bed"));
            Seed=1;
            SetTool(0);Quiet=true;View(TEXT("HomeOverview"),FVector(-1540,-695,1040),FVector(-125,0,0));return;
        }
        if(TestStep==6){
            View(TEXT("LilyPond"),FVector(1257,142,265),FVector(1560,600,36));return;
        }
        const int I=Garden.Nearest(-202,-700,3);
        if(I<0){Check(false,TEXT("Apple tree present"));FPlatformMisc::RequestExit(false);return;}
        const auto& Tree=S.Plants[I];
        const auto& Line=BranchLine(Tree,0);
        const FVector Tip=ShootPoint(I,Line.Tip,MaturePose(I));
        const FVector Base=ShootPoint(I,Line.Base,MaturePose(I));
        const FVector From=Tip+FVector(-290,-84,-28);
        if(TestStep==7){
            Quiet=false;SetTool(3);MessageTime=0;
            // Aim just above the branch to see which tips are available.
            for(int Height=32;Height<=96;Height+=8){
                const FVector Look=Tip+FVector(0,0,Height);
                AimShootAt(From,(Look-From).GetSafeNormal(),1000);
                if(!NearbyTips.IsEmpty()){
                    View(TEXT("BranchTips"),From,Look);return;
                }
            }
            Check(false,TEXT("Unselected tips are visible"));
            View(TEXT("BranchTips"),From,Tip);return;
        }
        if(TestStep==8){
            Check(!NearbyTips.IsEmpty()&&!AimUID,TEXT("Nearby branch hints appear before selection"));
            AimShootAt(From,(Tip-From).GetSafeNormal(),1000);
            Check(Precision&&AimUID==Tree.UID&&AimShoot>=0,TEXT("Pruners default to one apple branch"));
            View(TEXT("SingleCut"),From,Tip);return;
        }
        if(TestStep==9){
            Aim();
            const int Picked=AimShoot;
            Check(Picked>=0&&Action()&&Tree.Trim==(1u<<Picked)&&!Tree.Cuts,TEXT("Only marked branch removed"));
            View(TEXT("AfterCut"),From,Tip);return;
        }
        if(TestStep==10){
            Check(Garden.Undo(),TEXT("Reverse single cut"));Sync();AlongBranch=true;
            const FVector At=(Tip+Base)*.5;
            AimShootAt(From,(At-From).GetSafeNormal(),1000);
            Check(AimUID&&AimKeep>0&&AimKeep<255,TEXT("Alt previews a partial branch"));
            View(TEXT("Shorten"),From,At);return;
        }
        Reach=AimUID!=0;
        Check(Action(),TEXT("Partial cut applied"));
        MenuAction(TEXT("hints"));
        FString Bytes;State Loaded;
        Check(Save()&&FFileHelper::LoadFileToString(Bytes,*SaveFile)&&Decode(TCHAR_TO_UTF8(*Bytes),Loaded)&&
            Loaded.Home&&Loaded.Walk.Shared&&Loaded.Walk.Shaped&&!Loaded.Walk.Hints&&Encode(Loaded)==Encode(S),
            TEXT("Home keeps the walk, partial cut and painted tiles"));
        Check(TestScreens==11,TEXT("Complete home walk"));
        UE_LOG(LogTemp,Display,TEXT("Home walk complete. %d checks, %d screenshots, %d failures."),TestChecks,TestScreens,TestFailures);
        TestTime=0;MenuAction(TEXT("garden"));return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendTrunks"))){
        // Offset from the mature specimen in each planted bed, in centimetres.
        struct View { int Kind; double Distance,EyeZ,TargetZ,Angle; };
        constexpr View Views[]={
            {293,248,128,79,.67},{293,156,178,220,.29},{292,218,86,63,-.23},
            {291,184,101,55,.33},{240,192,131,65,.45},{261,120,134,125,.19},
            {281,105,68,50,.21},{287,129,171,155,.56},{299,218,99,67,.14}
        };
        constexpr int Stills=UE_ARRAY_COUNT(Views),Frames=72;
        constexpr int Cuts[]={0,2,3};
        const bool Movie=FParse::Param(FCommandLine::Get(),TEXT("ZendBarkFilm"));
        const int Frame=TestStep++;
        if(!Frame){Garden.New();Quiet=true;Menu=false;Sync();}
        if(Frame>=Stills+(Movie?Frames*int(UE_ARRAY_COUNT(Cuts)):0)){
            Check(TestScreens==Frame,TEXT("All trunk studies saved"));
            UE_LOG(LogTemp,Display,TEXT("Trunk studies complete. %d screenshots, %d failures."),TestScreens,TestFailures);
            FPlatformMisc::RequestExit(false);return;
        }
        const bool Still=Frame<Stills;
        const auto& V=Views[Still?Frame:Cuts[(Frame-Stills)/Frames]];
        const double T=Still?.5:double((Frame-Stills)%Frames)/(Frames-1);
        const double Angle=V.Angle+.84*(T-.5);
        Environment->WindOverride=5.f+T*3;
        for(const auto& P:Garden.Current.Plants)if(P.Kind==V.Kind&&Fraction(P)>=.99f){
            const FVector Base(P.X,P.Y,PlantZ(P));
            const FVector At=Base+FVector(V.Distance*FMath::Sin(Angle),-FaceSide(V.Kind)*V.Distance*FMath::Cos(Angle),V.EyeZ);
            const FVector Focus=Base+FVector(0,0,V.TargetZ);
            Eye->SetFieldOfView(68);
            const FString Name=Still?FString::Printf(TEXT("Trunk%d"),Frame):FString::Printf(TEXT("BarkFilm%03d"),Frame-Stills);
            TestShot(*Name,At,Focus);
            Eye->SetWorldRotation((Focus-At).Rotation());
            return;
        }
        Check(false,TEXT("Missing mature tree"));return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendSummits"))){
        if(!TestStep){Garden.New();Sync();}
        const bool Stills=FParse::Param(FCommandLine::Get(),TEXT("ZendLookoutsOnly"));
        constexpr int Duration=72;
        struct Outlook { FVector Start; double Yaw,Pitch; };
        const Outlook Shots[]={
            {{-850,-1420,1480},20,12}, {{-1350,-800,940},110,11},
            {{170,-2110,1230},200,10}, {{-350,1970,1450},290,11}
        };
        const int Frame=TestStep++;
        if(Frame==(Stills?4:Duration*int(UE_ARRAY_COUNT(Shots))+4)){
            Check(TestScreens==Frame,TEXT("All mountain views recorded"));
            UE_LOG(LogTemp,Display,TEXT("Summit %s complete. %d screenshots, %d failures."),Stills?TEXT("lookouts"):TEXT("tour"),TestScreens,TestFailures);
            FPlatformMisc::RequestExit(false);
            return;
        }
        const bool Ground=Frame<4;
        const int I=Ground?Frame:(Frame-4)/Duration;
        const auto& Shot=Shots[I];
        const double Phase=Ground?.5:double((Frame-4)%Duration)/(Duration-1);
        const double T=Phase*Phase*(3.-2.*Phase)-.5;
        const FRotator Aim(Ground?9.:Shot.Pitch+1.7*T,Shot.Yaw+T*19,0);
        FVector From=Shot.Start+FRotator(0,Shot.Yaw+90,0).Vector()*(520*T);
        if(Ground){
            if(I==0)From=FVector(-2570,-2390,169);
            if(I==3)From=FVector(-800,-1820,169);
            From.Z=169;
        }
        Quiet=true;Menu=false;
        Eye->SetFieldOfView(Ground?78:51);
        const FString Name=Ground?FString::Printf(TEXT("Lookout%d"),I):FString::Printf(TEXT("Summit%03d"),Frame-4);
        TestShot(*Name,From,From+Aim.Vector()*50000);
        Eye->SetWorldRotation(Aim);
        return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendArboretum"))){ArboretumTour();return;}
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendGardenTour"))){GardenTour();return;}
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendCloseWork"))){CloseWork();return;}
    const bool GroveReview=FParse::Param(FCommandLine::Get(),TEXT("ZendGroveBeds"));
    if(GroveReview){
        if(!TestStep){
            if(TestTime<2)return;
            Menu=false;Quiet=true;Garden.New();Sync();
            TestStep=189+GroveStart-InnerCount;
        }
        if(TestStep==476){
            Check(TestScreens==VarietyCount-GroveStart,TEXT("Every new bed photographed"));
            UE_LOG(LogTemp,Display,TEXT("Arboretum beds complete. %d screenshots, %d failures."),TestScreens,TestFailures);
            FPlatformMisc::RequestExit(false);return;
        }
    }
    if(!GroveReview&&FParse::Param(FCommandLine::Get(),TEXT("ZendToolCheck"))){
        // Replay through the normal equipment and cut paths. Capture a fixed
        // timestep so a slow screenshot writer cannot change the open angle.
        constexpr int Frames=150;
        const int Frame=TestStep;
        if(!Frame){
            Garden.New(false);Garden.Current.Plants.clear();
            Plant P;P.UID=144;P.Kind=41;P.Age=Profiles[P.Kind].Days;P.Y=-1250;
            Garden.Current.NextUID=145;
            Garden.Current.Plants.push_back(P);Sync();
            SetTool(1);Eye->SetFieldOfView(70);
            Check(ShootCount(P)==6,TEXT("Six individual dahlia stems"));
            AimShootAt(FVector::ZeroVector,FVector::ForwardVector,0);
        }
        if(Frame>=Frames+1&&Frame<Frames+7){
            const int Stage=(Frame-Frames-1)%3;
            const bool Tree=Frame>=Frames+4;
            if(Stage==0){
                Garden.New(false);Garden.Current.Plants.clear();
                Plant P;P.Kind=Tree?77:26;P.UID=144;P.Age=Profiles[P.Kind].Days;P.Y=-1250;
                Garden.Current.NextUID=145;Garden.Current.Plants.push_back(P);
                Garden.Current.ReducedMotion=false;Quiet=false;AimUID=0;AimShoot=-1;
                SetTool(3);Precision=true;MessageTime=0;Sync();Carry(.18f);
            }
            auto& P=Garden.Current.Plants[0];
            const int Branch=Tree?0:10;
            const unsigned Mask=1u<<Branch;
            const auto& S=BranchLine(P,Branch);
            const FVector Tip=MaturePose(0).TransformPosition(FVector(S.Tip[0],S.Tip[1],S.Tip[2]));
            const FVector From=Tip+(Tree?FVector(-265,-96,3):FVector(-177,-58,107));
            // TestShot clears Reach between captures. Aim each frame like
            // the input path, including the frame that requests the cut.
            if(Stage>0)AimShootAt(From,(Tip-From).GetSafeNormal(),570);
            if(Stage==1){
                Check(AimUID==P.UID&&AimShoot==Branch,TEXT("Target a woody bough"));
                for(const auto& Key:FormKeys[PlantForm(P)*3+2])
                    Check(Batches[Key]->PerInstanceSMCustomData[4]==float(Branch+1),TEXT("Attached organs share the preview"));
            }
            if(Stage==2){
                Check(Action()&&P.Trim==Mask,TEXT("Snip bough on a woody specimen"));
                for(const auto& Key:FormKeys[PlantForm(P)*3+2])
                    Check(Batches[Key]->PerInstanceSMCustomData[2]==float(Mask),TEXT("Attached organs share the cut"));
            }
            TestShot(*FString::Printf(TEXT("%s%d"),Tree?TEXT("AcerBough"):TEXT("HydrangeaCane"),Stage),From,Tip);Next();return;
        }
        if(Frame>=Frames+7){
            Check(TestScreens==Frames+6,TEXT("Woody cuts and complete animation captured"));
            UE_LOG(LogTemp,Display,TEXT("Hand tools complete. %d checks, %d screenshots, %d failures."),TestChecks,TestScreens,TestFailures);
            FPlatformMisc::RequestExit(false);return;
        }
        if(Frame==Frames){
            Check(TestScreens==Frames,TEXT("All handheld animation frames captured"));
            Check(Garden.Undo()&&Garden.Current.Plants[0].Trim!=0,TEXT("Undo one of two cuts"));Sync();
            Check(Garden.Undo()&&Garden.Current.Plants[0].Trim==0,TEXT("Undo remaining fine cut"));Sync();
            SetTool(3);Precision=false;Target={0,-1250,4};Reach=true;
            Check(Action()&&Garden.Current.Plants[0].Pruned==1,TEXT("Area cut unaffected"));
            Garden.Current.ReducedMotion=true;
            for(int K=1;K<=8;++K){
                SetTool(K);Carry(.016f);
                Check(HeldTool==K&&Raise==1&&Implements.Num()>0&&Implements[0]->GetStaticMesh(),
                    TEXT("Instant reduced-motion equip"));
            }
            Quiet=true;Carry(.016f);
            Check(!HeldTool&&Implements.IsEmpty(),TEXT("Quiet walk puts tools away"));
            Next();return;
        }
        const float Time=Frame/15.f;
        Environment->WindOverride=Time*.55f;
        const float Walk=1-FMath::SmoothStep(0.f,2.25f,Time);
        FVector From(-104-134*Walk,-1250+31*Walk,115+46*Walk);
        FVector Focus(0,-1250,56);
        if(Frame==29)SetTool(2);
        if(Frame==46){
            Target=FVector(0,-1250,4);Reach=true;
            Check(Action(),TEXT("Water with the equipped can"));Changed();
            PourSpot=Target;UseTime=1;
        }
        if(Frame==62){SetTool(3);Precision=true;MessageTime=0;}
        if(Frame>35&&Frame<65)Focus.Z-=49*FMath::SmoothStep(35.f,45.f,float(Frame))*(1-FMath::SmoothStep(55.f,65.f,float(Frame)));
        if(Frame>=69&&Frame<119){
            const auto& P=Garden.Current.Plants[0];
            auto Tip=[&](int J){
                const auto* V=BranchLine(P,J).Tip;
                return MaturePose(0).TransformPosition(FVector(V[0],V[1],V[2]));
            };
            const FVector A=Tip(3),B=Tip(5);
            Focus=FMath::Lerp(Focus,FMath::Lerp(A,B,FMath::SmoothStep(87.f,97.f,float(Frame))),
                FMath::SmoothStep(69.f,75.f,float(Frame))*(1-FMath::SmoothStep(110.f,118.f,float(Frame))));
            if((Frame>=75&&Frame<=82)||(Frame>=97&&Frame<=104)){
                const FVector Direction=(Focus-From).GetSafeNormal();
                if(Frame==75){
                    AimShootAt(From,Direction,12);
                    Check(!AimUID,TEXT("Solid surfaces stop a snip"));
                }
                AimShootAt(From,Direction,570);
                if(Frame==82||Frame==104){
                    const int Branch=AimShoot;
                    Check(AimUID==144&&Branch==(Frame==82?3:5),TEXT("Aim selects intended stem"));
                    Check(Action(),TEXT("Remove only the selected shoot"));
                    const unsigned Mask=Frame==82?8u:40u;
                    Check(Garden.Current.Plants[0].Trim==Mask&&Garden.Current.Basket[41]==0,
                        TEXT("Cut leaves harvest and neighbours intact"));
                    Check(Batches[TEXT("Plant:DahliaLeaf")]->PerInstanceSMCustomData[2]==float(Mask),
                        TEXT("GPU receives the exact cut mask"));
                    State Saved;
                    Check(Decode(Encode(Garden.Current),Saved)&&Saved.Plants[0].Trim==Mask,TEXT("Saved crown shape"));
                    UseTime=1;
                }
            }
        }
        if(Frame==119)SetTool(4);
        if(Frame==132)SetTool(7);
        if(Frame==141)UseTime=1;
        TestShot(*FString::Printf(TEXT("Hands%03d"),Frame),From,Focus);
        GetCharacterMovement()->Velocity=FVector(Walk*128,0,0);
        Carry(1.f/15);
        if(Frame==52)Check(Spray&&Spray->IsVisible(),TEXT("Water flows out of the rose"));
        Next();return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendBotanyCheck"))){
        if(!TestStep&&TestTime<2)return;
        Quiet=true;Menu=false;Environment->WindOverride=0;
        if(!TestStep){
            Garden.New();Sync();
            int LayerCount=0;
            for(int Slot=0;Slot<FormKeys.Num();++Slot){
                const auto& Form=FormKeys[Slot];
                if(Slot>=3*Zend::PlantCount&&Slot<3*GroveForm&&!SecondCrown[Slot/3-Zend::PlantCount]){
                    Check(Form.IsEmpty(),TEXT("Only alternate species have a second crown"));
                    continue;
                }
                Check(!Form.IsEmpty(),TEXT("Plant has foliage"));
                if(Form.IsEmpty())continue;
                const auto* Leaves=Batches[Form[0]];
                for(const auto& Key:Form){
                    const auto* Part=Batches[Key];
                    const int N=Part->GetInstanceCount();
                    Check(Part->GetMaterial(0)&&N==Leaves->GetInstanceCount()
                        &&Part->PerInstanceSMCustomData.Num()==N*PlantData
                        &&Part->PerInstanceSMCustomData==Leaves->PerInstanceSMCustomData,
                        TEXT("Shared growth and habit across plant parts"));
                    for(int J=0;J<N;++J){
                        FTransform A,B;
                        Check(Part->GetInstanceTransform(J,A)&&Leaves->GetInstanceTransform(J,B)
                            &&A.Equals(B),TEXT("Aligned plant attachment"));
                    }
                    if(Key.EndsWith(TEXT("Peel"))||Key.EndsWith(TEXT("PeelFar"))||Key.EndsWith(TEXT("Floret")))++LayerCount;
                }
            }
            Check(LayerCount==30,TEXT("All fruit and flower stage layers"));
        }
        struct View {const TCHAR* Name;FVector From,Focus;};
        const View Walk[]={
            {TEXT("Entrance"),{-750,-150,168},{-60,6,89}},
            {TEXT("Willow"),{2920,-210,165},{3360,0,36}},
            {TEXT("OrchardWalk"),{-4400,2440,163},{-2750,2950,324}},
            {TEXT("Borders"),{-1300,-1000,170},{300,-1250,80}},
            {TEXT("Valley"),{4530,1500,168},{7950,350,968}},
            {TEXT("Highlands"),{-850,-1420,1870},{10950,4200,3160}},
            {TEXT("Lawn"),{3930,-165,41},{3990,-100,13}}
        };
        constexpr int Wide=UE_ARRAY_COUNT(Walk);
        const bool Sanctuary=FParse::Param(FCommandLine::Get(),TEXT("ZendSanctuary"));
        static const View Outdoors[]={
            {TEXT("Valley"),{4530,1500,168},{7950,350,968}},
            {TEXT("Highlands"),{-850,-1420,1870},{10950,4200,3160}},
            {TEXT("Lawn"),{3930,-165,41},{3990,-100,13}},
            {TEXT("Clouds"),{-2030,290,195},{-5920,-1000,1950}},
            {TEXT("Ridge"),{170,-2110,1370},{-9820,-4500,2710}},
            {TEXT("Pond"),{2860,-398,119},{3280,0,84}},
            {TEXT("Rain"),{620,-224,173},{2260,634,320}},
            {TEXT("Afterglow"),{2590,-377,159},{3290,210,205}},
            {TEXT("West"),{-1450,-910,234},{-4150,3860,930}}
        };
        const int Start=4+(Sanctuary?int(UE_ARRAY_COUNT(Outdoors)):0);
        if(Sanctuary&&TestStep>=4&&TestStep<Start){
            const auto& Shot=Outdoors[TestStep-4];
            Garden.Current.Rain=TestStep==10;
            Garden.Current.Dusk=TestStep>=11;
            Sync();
            Eye->SetFieldOfView(TestStep==4||TestStep==6?46:TestStep==7?83:65);
            TestShot(Shot.Name,Shot.From,Shot.Focus);Next();return;
        }
        if(TestStep>=Start&&(Sanctuary||FParse::Param(FCommandLine::Get(),TEXT("ZendPetalCheck")))){
            // Keep the four timed walks intact. Photograph individual mature plants
            // at one fixed nursery bed so that bounds changes cannot reframe them.
            struct Portrait {const TCHAR* Key;float Z,Distance,Elevation;};
            static const Portrait Studies[]={
                {TEXT("Dahlia"),70,103,46},
                {TEXT("Peony"),60,104,49},
                {TEXT("Zinnia"),43,39,45},
                {TEXT("Coneflower"),62,85,28},
                {TEXT("BlackEyedSusan"),55,84,28},
                {TEXT("Cornflower"),53,68,30},
                {TEXT("Cosmos"),69,80,29},
                {TEXT("Daisy"),42,62,35},
                {TEXT("Poppy"),31,60,41},
                {TEXT("Tulip"),34,57,30},
                {TEXT("Iris"),69,99,34},
                {TEXT("Cattleya"),34,86,32},
                {TEXT("Sunflower"),146,84,6},
                {TEXT("SweetViolet"),9,32,46},
                {TEXT("Daffodil"),22,45,28},
                {TEXT("Crocus"),6,25,41},
                {TEXT("Basil"),32,67,37},
                {TEXT("Lettuce"),15,75,47},
                {TEXT("Strawberry"),12,74,17},
                {TEXT("Pepper"),44,75,21},
                {TEXT("AutumnFern"),29,149,45},
                {TEXT("Aloe"),29,99,33},
                {TEXT("Houseleek"),7,57,54},
                {TEXT("SnowballEcheveria"),7,37,49},
                {TEXT("Jade"),51,117,23},
                {TEXT("Boxwood"),98,131,19},
                {TEXT("Gardenia"),88,141,28},
                {TEXT("Acer"),282,930,6},
                {TEXT("SilverBirch"),526,1790,6},
                {TEXT("Magnolia"),427,1460,7},
                {TEXT("Sakura"),326,1180,7},
            };
            static const Portrait Blossoms[]={
                {TEXT("Dahlia"),72,84,38},
                {TEXT("Peony"),61,97,44},
                {TEXT("Tulip"),33,53,25},
                {TEXT("Crocus"),7,22,35},
                {TEXT("Poppy"),32,56,34},
                {TEXT("Zinnia"),42,48,38},
                {TEXT("Cosmos"),68,81,32},
                {TEXT("Daisy"),42,58,36},
                {TEXT("Coneflower"),62,82,25},
                {TEXT("Cattleya"),33,80,30},
                {TEXT("Iris"),68,84,30},
                {TEXT("Daffodil"),26,44,22},
                {TEXT("Lupine"),77,91,17},
                {TEXT("Bluebell"),22,44,17},
                {TEXT("WoodlandSunflower"),94,105,26},
                {TEXT("Pea"),58,109,19},
                {TEXT("LilyOfTheValley"),14,30,10},
                {TEXT("Foxglove"),109,107,16},
                {TEXT("SweetPea"),129,142,20},
                {TEXT("Campion"),42,69,31},
                {TEXT("Yarrow"),49,65,27},
                {TEXT("Flannel"),39,60,31},
                {TEXT("ChocolateLily"),50,68,26},
                {TEXT("Snowdrop"),11,22,11},
                {TEXT("Snapdragon"),103,127,18},
                {TEXT("Columbine"),44,85,29},
                {TEXT("Chamomile"),17,36,37},
            };
            const int Index=TestStep-Start;
            const int Count=Sanctuary?int(UE_ARRAY_COUNT(Blossoms)):int(UE_ARRAY_COUNT(Studies));
            if(Index>=Count){
                UE_LOG(LogTemp,Display,TEXT("%s review complete. %d screenshots, %d failures."),Sanctuary?TEXT("Sanctuary"):TEXT("Petal"),TestScreens,TestFailures);
                FPlatformMisc::RequestExit(false);return;
            }
            const auto& Shot=Sanctuary?Blossoms[Index]:Studies[Index];
            Garden.New(false);
            Garden.Current.Plants.clear();
            int K=0;
            while(K<Zend::PlantCount&&FString(UTF8_TO_TCHAR(Zend::PlantKeys[Looks[K].Parent]))!=Shot.Key)++K;
            if(K==Zend::PlantCount){Check(false,TEXT("Unknown study specimen"));FPlatformMisc::RequestExit(false);return;}
            Plant Specimen;Specimen.UID=144;Specimen.Kind=K;Specimen.Age=Profiles[K].Days;
            Specimen.X=0;Specimen.Y=-1250;
            Garden.Current.Plants.push_back(Specimen);Sync();
            const FString Prefix=FString(TEXT("Plant:"))+Shot.Key+(SecondCrown[K]?TEXT("Crown"):TEXT(""));
            auto* Foliage=Batches.FindRef(Prefix+TEXT("Leaf"));
            Check(Foliage&&Foliage->GetInstanceCount()==1,TEXT("One mature specimen in the nursery"));
            Eye->SetFieldOfView(43);
            const FVector TargetPoint(Specimen.X,Specimen.Y,PlantZ(Specimen)+Shot.Z);
            const float Azimuth=FString(Shot.Key)==TEXT("Sunflower")?48.f:-104.f;
            const FVector Offset=FRotator(Shot.Elevation,Azimuth,0).Vector()*Shot.Distance;
            TestShot(Shot.Key,TargetPoint+Offset,TargetPoint);Next();return;
        }
        if(TestStep<Wide){
            const auto& Shot=Walk[TestStep];
            Eye->SetFieldOfView(TestStep<4?76:TestStep==5?65:46);
            TestShot(Shot.Name,Shot.From,Shot.Focus);Next();return;
        }
        struct Macro { const TCHAR* Key;FVector Focus;float Distance; };
        const Macro Flowers[]={
            {TEXT("Hydrangea"),{-73.482,46.416,143.46},76},
            {TEXT("Lilac"),{-78.749,35.670,180.413},92},
            {TEXT("Snowball"),{-87.564,-4.607,195.896},85},
            {TEXT("Spirea"),{-66.803,23.847,54.914},85},
            {TEXT("Lemon"),{-137.225,25.434,316.749},47},
            {TEXT("Apple"),{-213.99,40.727,346.931},49},
            {TEXT("Pear"),{-153.059,34.998,558.377},54},
            {TEXT("Rose"),{0,0,66},98},
            {TEXT("BostonFern"),{0,0,32},119},
            {TEXT("Sunflower"),{0,0,131},138},
            {TEXT("Lavender"),{0,0,42},77},
            {TEXT("Tomato"),{0,0,53},117}
        };
        const int I=TestStep-Wide;
        if(I<int(UE_ARRAY_COUNT(Flowers))){
            const auto& Study=Flowers[I];
            auto* Part=GetBatch(FString(TEXT("Plant:"))+Study.Key+TEXT("Leaf"));
            FTransform T;
            Check(Part&&Part->GetInstanceTransform(0,T),TEXT("Mature specimen at photo anchor"));
            const FVector Focus=T.TransformPosition(Study.Focus);
            const FVector From=Focus+T.TransformVectorNoScale(FVector(-1,.095,.16))*Study.Distance;
            Eye->SetFieldOfView(42);
            TestShot(Study.Key,From,Focus);Next();return;
        }
        if(I==int(UE_ARRAY_COUNT(Flowers))){
            Garden.New(false);
            for(int J=0;J<3;++J){
                Plant P;P.UID=70+J;P.Kind=14;P.Age=Profiles[14].Days;P.X=4890;P.Y=2800+104*J;
                Garden.Current.Plants.push_back(P);
            }
            Sync();
            const auto& Habits=Batches[TEXT("Plant:RoseLeaf")]->PerInstanceSMCustomData;
            Check(Habits.Num()==3*PlantData&&Habits[0]!=Habits[PlantData]&&Habits[PlantData]!=Habits[2*PlantData]&&Habits[0]!=Habits[2*PlantData],
                TEXT("Distinct stable rose habits"));
            Eye->SetFieldOfView(50);
            TestShot(TEXT("RoseTrio"),{4500,2904,143},{4890,2904,52});Next();return;
        }
        UE_LOG(LogTemp,Display,TEXT("Botany review complete. %d screenshots, %d failures."),TestScreens,TestFailures);
        FPlatformMisc::RequestExit(false);return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendDetailCheck"))){
        // A second lens inside the garden. These transforms are confined to
        // the disposable photo session and never added to the player's save.
        if(!TestStep&&TestTime<2)return;
        Quiet=true;Menu=false;Environment->WindOverride=0;
        auto Shot=[&](const TCHAR* Name,FVector From,FVector Focus,float Fov=41){
            Eye->SetFieldOfView(Fov);
            auto& Lens=Eye->PostProcessSettings;
            Lens.bOverride_DepthOfFieldFocalDistance=true;
            Lens.DepthOfFieldFocalDistance=FVector::Distance(From,Focus);
            Lens.bOverride_DepthOfFieldFstop=true;
            Lens.DepthOfFieldFstop=FMath::Clamp(690./Lens.DepthOfFieldFocalDistance,2.2,12.);
            TestShot(Name,From,Focus);Next();
        };
        if(!TestStep){
            Garden.New();Sync();
            Shot(TEXT("Shore"),FVector(3130,30,75),FVector(3249,-46,18));return;
        }
        if(TestStep==1){Shot(TEXT("Basin"),FVector(-101,4071,151),FVector(0,4170,93),46);return;}
        if(TestStep==2){Shot(TEXT("Jets"),FVector(-4970,142,132),FVector(-4850,0,69),45);return;}
        if(TestStep==3){Shot(TEXT("Reeds"),FVector(-4953,827,125),FVector(-4850,800,109),44);return;}
        if(TestStep==4){Shot(TEXT("ChairArm"),FVector(616,4123,79),FVector(530,4170,68),49);return;}
        if(TestStep==5){Shot(TEXT("ToolShelf"),FVector(-876,-636,127),FVector(-760,-610,98),53);return;}
        if(TestStep==6){Shot(TEXT("Spigot"),FVector(4761,-701,49),FVector(4812,-750,32),47);return;}
        if(TestStep==7){
            Garden.Current.Dusk=true;Sync();
            Shot(TEXT("Evening"),FVector(2310,-244,127),FVector(2610,-116,66),52);return;
        }
        if(TestStep==8){Shot(TEXT("Glow"),FVector(2604,-253,93),FVector(2670,-195,72));return;}
        if(TestStep==9){Shot(TEXT("StillWater"),FVector(3060,122,98),FVector(3362,12,31),58);return;}
        UE_LOG(LogTemp,Display,TEXT("Detail review complete. %d screenshots, %d failures."),TestScreens,TestFailures);
        FPlatformMisc::RequestExit(false);return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendFurnitureCheck"))){
        if(!TestStep&&TestTime<2)return;
        Quiet=true;Menu=false;Environment->WindOverride=0;
        const FVector Lawn(4890,2800,0);
        if(TestStep<ObjectCount){
            if(!TestStep){Garden.New(false);Garden.Current.Coins=500;}
            else Check(Garden.Pack(Garden.Current.Props.back().UID)&&Garden.Current.Coins==500,TEXT("Full catalogue refund"));
            const auto& Spec=Objects[TestStep];
            const auto Pieces=GardenParts(UTF8_TO_TCHAR(Spec.Mesh));
            BuildKind=TestStep;BuildYaw=45;Reach=true;Target=Lawn;Quiet=false;ShowCursor();Quiet=true;
            Check(Previews.Num()==Pieces.Num(),TEXT("Complete preview assembly"));
            Cancel();
            const bool Bought=Garden.Buy(TestStep,Lawn.X,Lawn.Y,0);
            Check(Bought,TEXT("Purchase on open lawn"));
            if(!Bought){FPlatformMisc::RequestExit(false);return;}
            Sync();
            const FString Mesh=UTF8_TO_TCHAR(Spec.Mesh);
            if(Mesh==TEXT("KitArbor")||Mesh==TEXT("Pergola")||Mesh==TEXT("KitGazebo")||
               Mesh==TEXT("KitArchedBridge")||Mesh==TEXT("KitShadeCanopy")){
                const bool Bridge=Mesh==TEXT("KitArchedBridge");
                const FVector Offset=Bridge?FVector(0,230,0):FVector(230,0,0);
                const FVector At=Lawn+FVector(0,0,105);
                Check(!GetWorld()->LineTraceTestByChannel(At-Offset,At+Offset,ECC_Visibility,FCollisionQueryParams(NAME_None,false,this)),
                    TEXT("Central passage through open furniture is unobstructed"));
            }
            for(const auto& Key:Pieces){
                auto* Part=GetBatch(TEXT("Prop:")+Key);
                FTransform T;
                Check(Part&&Part->GetInstanceTransform(Part->GetInstanceCount()-1,T)&&T.GetLocation().Equals(Lawn,1),
                      TEXT("Every placed part shares the purchased anchor"));
            }
            const double H=Spec.Height,D=Spec.X*2,W=Spec.Y*2;
            const bool Low=H<W*.46;
            const double Pitch=Low?.535:H>W*1.5?.135:.315;
            const double Yaw=TestStep==19?.14:.377;
            const double Distance=FMath::Max(W*.93+D*.36,(H+Pitch*(D+W*.28))*1.72)*1.567;
            Eye->SetFieldOfView(46);
            auto& Lens=Eye->PostProcessSettings;
            Lens.bOverride_DepthOfFieldFocalDistance=true;
            Lens.DepthOfFieldFocalDistance=Distance-.18*D;
            Lens.bOverride_DepthOfFieldFstop=true;
            Lens.DepthOfFieldFstop=FMath::Clamp(690./Distance,1.8,11.);
            const FVector Focus=Lawn+FVector(0,0,H*.488);
            const FVector Offset(-cos(Yaw)*cos(Pitch),sin(Yaw)*cos(Pitch),sin(Pitch));
            TestShot(*FString::Printf(TEXT("Shop%02d"),TestStep),Focus+Offset*Distance,Focus);Next();return;
        }
        const int I=TestStep-ObjectCount;
        if(!I){
            Check(Garden.Pack(Garden.Current.Props.back().UID)&&Garden.Current.Coins==500,TEXT("Last refund"));
            Eye->PostProcessSettings.bOverride_DepthOfFieldFocalDistance=false;
            Garden.New();Sync();
            TestShot(TEXT("Workbench"),FVector(4540,721,252),FVector(4850,650,79));Next();return;
        }
        if(I>=1&&I<=3){
            const FVector Focus(4850,650+(I-2)*78,95);
            TestShot(*FString::Printf(TEXT("Tools%d"),I),Focus+FVector(-62,5,139),Focus);Next();return;
        }
        if(I==4){TestShot(TEXT("Shallows"),FVector(3180,-110,79),FVector(3360,-38,14));Next();return;}
        if(I==5){TestShot(TEXT("Valley"),FVector(4530,1500,168),FVector(7950,350,968));Next();return;}
        if(I==6){Eye->SetFieldOfView(65);TestShot(TEXT("Hills"),FVector(-850,-1420,1870),FVector(10950,4200,3160));Next();return;}
        if(I==7){
            Eye->SetFieldOfView(42);
            for(const auto& Key:GardenParts(TEXT("StoneTrough")))Add(Key,FTransform(Lawn));
            TestShot(TEXT("StoneTrough"),Lawn+FVector(-207,81,113),Lawn+FVector(0,0,41));Next();return;
        }
        if(I==8){
            TestShot(TEXT("RockBank"),FVector(3490,186,83),FVector(3400,35,13));Next();return;
        }
        // Local mature organ coordinates from organ_detail.py. Use the actual
        // mesh instance to include garden fit, heading and growth transforms.
        struct Study{const TCHAR* Key; FVector Focus; float Distance;};
        const Study Studies[]={
            {TEXT("Hydrangea"),FVector(-73.482,46.416,143.460),132},
            {TEXT("Lilac"),FVector(-78.749,35.670,180.413),132},
            {TEXT("Snowball"),FVector(-87.564,-4.607,195.896),132},
            {TEXT("Spirea"),FVector(-66.803,23.847,54.914),132},
            {TEXT("Lemon"),FVector(-137.225,25.434,316.749),65},
            {TEXT("Apple"),FVector(-213.990,40.727,346.931),65},
            {TEXT("Pear"),FVector(-153.059,34.998,558.377),65},
        };
        if(I<9+int(UE_ARRAY_COUNT(Studies))){
            const auto& StudyView=Studies[I-9];
            auto* Part=GetBatch(FString(TEXT("Plant:"))+StudyView.Key+TEXT("Leaf"));
            FTransform T;
            Check(Part&&Part->GetInstanceTransform(0,T),TEXT("Flower or fruit study found a mature plant"));
            const FVector Focus=T.TransformPosition(StudyView.Focus);
            const FVector Offset=T.TransformVectorNoScale(FVector(-1,.095,.16))*StudyView.Distance;
            TestShot(StudyView.Key,Focus+Offset,Focus);Next();return;
        }
        UE_LOG(LogTemp,Display,TEXT("Furniture review complete. %d checks, %d screenshots, %d failures."),TestChecks,TestScreens,TestFailures);
        FPlatformMisc::RequestExit(false);return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendGroveCheck"))){
        if(TestStep==0){
            if(TestTime<2)return;
            Garden.New();Sync();Environment->WindOverride=0;
            const TCHAR* Pieces[]={TEXT("PondBank"),TEXT("PondBed"),TEXT("PondBloom"),TEXT("PondSurface"),TEXT("PondLight")};
            BuildKind=15;BuildYaw=45;Reach=true;Target=FVector(4890,2800,0);ShowCursor();
            Check(Previews.Num()==5,TEXT("Pond preview has all five layers"));
            for(auto* Part:Previews){
                FTransform T;
                Check(Part->GetInstanceTransform(0,T)&&T.GetLocation().Equals(Target,1)&&FMath::IsNearlyEqual(T.Rotator().Yaw,45.,.1),
                    TEXT("Each pond preview layer moves and rotates together"));
            }
            Cancel();Quiet=true;
            Check(!Previews.Num(),TEXT("Cancel clears all preview layers"));
            for(const auto* Piece:Pieces){
                auto* Part=GetBatch(FString(TEXT("Prop:"))+Piece);
                FTransform T;
                Check(Part&&Part->GetInstanceCount()==1&&Part->GetInstanceTransform(0,T)&&T.GetLocation().Equals(FVector(3350,0,0),1),
                    TEXT("Placed pond layers share a single anchor"));
            }
            TestShot(TEXT("WillowWater"),FVector(2920,-210,165),FVector(3360,0,36));Next();return;
        }
        if(TestStep==1){TestShot(TEXT("WaterLilies"),FVector(3180,-110,79),FVector(3360,-38,14));Next();return;}
        if(TestStep==2){TestShot(TEXT("Bank"),FVector(3490,186,83),FVector(3400,35,13));Next();return;}
        if(TestStep==3){TestShot(TEXT("Orchard"),FVector(-4400,2440,163),FVector(-2750,2950,324));Next();return;}
        if(TestStep==4){TestShot(TEXT("GumBark"),FVector(1230,3300,142),FVector(967,3610,242));Next();return;}
        if(TestStep==5){TestShot(TEXT("OliveBark"),FVector(-1150,2710,154),FVector(-1450,2900,147));Next();return;}
        if(TestStep<19){
            const int Kinds[]={75,76,77,78,79,80,81,82,83,84,89,91,92};
            const int K=Kinds[TestStep-6];
            int I=0;while(I<ExhibitCount&&ExhibitKind(I)!=K)++I;
            const auto B=Exhibit(I);
            const float H=Profiles[K].Height*100;
            for(const TCHAR* Stage:{TEXT("Young"),TEXT("Developing"),TEXT("")}){
                const FString Base=OccupiedForm(TEXT("Plant:")+FString(UTF8_TO_TCHAR(Zend::PlantKeys[Looks[K].Parent]))+Stage);
                FTransform Leaf,Wood;
                Check(GetBatch(Base+TEXT("Leaf"))->GetInstanceTransform(0,Leaf)
                    &&GetBatch(Base+TEXT("Stem"))->GetInstanceTransform(0,Wood)
                    &&Leaf.Equals(Wood)&&FMath::IsNearlyEqual(Leaf.GetScale3D().X,Leaf.GetScale3D().Z,.001),
                    TEXT("Tree and bark retain authored proportions at every stage"));
            }
            const FVector Focus(B.X+36,B.Y,H*.46f);
            TestShot(*FString::Printf(TEXT("HomeBed%03d"),K),Focus+FVector(-B.Width*.14,H*1.35f,H*.95f),Focus);Next();return;
        }
        if(TestStep==19){
            TestShot(TEXT("HomeAerial"),FVector(-4800,-5800,8300),FVector(0,0,80));Next();return;
        }
        if(TestStep==20){
            Garden.Current.Dusk=true;Sync();
            TestShot(TEXT("PondDusk"),FVector(3080,-114,126),FVector(3350,12,37));Next();return;
        }
        UE_LOG(LogTemp,Display,TEXT("Grove review complete. %d checks, %d screenshots, %d failures."),TestChecks,TestScreens,TestFailures);
        FPlatformMisc::RequestExit(false);return;
    }
    // Short display-only pass for additional desktop resolutions. No save writes.
    if(FParse::Param(FCommandLine::Get(),TEXT("ZendJournalCheck"))){
        if(TestStep==0){
            if(TestTime<2)return;
            Garden.New();Sync();Environment->WindOverride=0;
            auto* Panel=Cast<AStarterHUD>(GetWorld()->GetFirstPlayerController()->GetHUD())->Interface.Get();
            OpenMenu(4);
            Panel->Activate(TEXT("view"));Panel->Activate(TEXT("hands"));
            Check(Garden.Current.ThirdPerson&&Garden.Current.Bare,TEXT("Settings offer both gardener options"));
            const FVector Kneel=GetActorLocation()-FVector(0,0,24);
            const auto Camera=ViewOrigin(Kneel,FRotator::ZeroRotator);
            Check(Camera.Z>0&&Camera.Z>=Kneel.Z-4,TEXT("Kneeling keeps the camera above the lawn"));
            Seated=true;
            Check(ViewOrigin(GetActorLocation()+FVector(0,0,22),FRotator::ZeroRotator).Z>=GetActorLocation().Z,
                TEXT("Seated camera stays above the bench"));
            Seated=false;
            Panel->Activate(TEXT("view"));Panel->Activate(TEXT("hands"));
            Check(!Garden.Current.ThirdPerson&&!Garden.Current.Bare,TEXT("Settings restore gloves and first person"));
            OpenMenu(0);
            Panel->Activate(TEXT("fav306"));
            Panel->Filter(TEXT(""),TEXT("Favourites"));
            Check(Panel->VisiblePlants()==1&&Garden.Current.Favourite(306)&&!Garden.Current.Favourite(50),
                TEXT("Final favourite is in its own bank"));
            Panel->Activate(TEXT("fav306"));Panel->Filter(TEXT(""));
            Panel->Activate(TEXT("info306"));Panel->Activate(TEXT("seed306"));
            Check(Seed==306&&!Menu,TEXT("Select the last new photo from the journal"));
            Seed=1;MessageTime=0;
        }
        if(TestStep<6){
            OpenMenu(TestStep);
            TestShot(*FString::Printf(TEXT("Page%d"),TestStep),FVector(-1050,-800,190),FVector(-120,30,40));Next();return;
        }
        if(TestStep==6){
            Menu=false;Quiet=true;
            TestShot(TEXT("Workbench"),FVector(4690,620,189),FVector(4850,660,90));Next();return;
        }
        if(TestStep==7){
            TestShot(TEXT("Pond"),FVector(2920,-210,165),FVector(3360,0,36));Next();return;
        }
        if(TestStep==8){TestStep=484;TestTime=0;}
        if(TestStep==508){
            UE_LOG(LogTemp,Display,TEXT("Journal review complete. %d screenshots, %d failures."),TestScreens,TestFailures);
            FPlatformMisc::RequestExit(false);return;
        }
    }
    if(TestResume){
        if(TestStep==0){
            if(TestTime<2)return;
            Check(!ProtectSave,TEXT("Restart opens the valid starter save"));
            Check(Garden.Current.Orders==1&&Garden.Current.Coins==60,TEXT("Restart retains the earned economy and request progress"));
            Check(Garden.Current.Plants.size()==6&&Garden.Current.Stored.empty(),TEXT("Restart retains all plants after container replanting"));
            Check(Garden.Current.Props.size()==1&&Garden.Current.Props[0].Kind==1,TEXT("Restart rebuilds the purchased chair"));
            Check(Garden.Current.Terrain[0]==20&&Garden.Current.Paths.size()==1,TEXT("Restart rebuilds shaped terrain and the raked path"));
            Check(FVector::Dist2D(GetActorLocation(),FVector(350,-500,0))<1,TEXT("Restart restores the saved player position"));
            Check(PropColliders.Num()==1&&TerrainColliders.Num()==16,TEXT("Restart rebuilds physical collision"));
            TestShot(TEXT("StarterResume"),FVector(-210,-660,250),FVector(-450,-390,40));Next();return;
        }
        const FString Report=FString::Printf(TEXT("{\"checks\":%d,\"failures\":%d,\"screenshots\":%d}\n"),TestChecks,TestFailures,TestScreens);
        FFileHelper::SaveStringToFile(Report,*(TestFolder/TEXT("starter-resume.json")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        UE_LOG(LogTemp,Display,TEXT("Starter restart ready. %d checks, %d failures."),TestChecks,TestFailures);FPlatformMisc::RequestExit(false);return;
    }
    auto* PC=Cast<APlayerController>(GetController());
    auto Key=[&](FKey K,bool Down){PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down?IE_Pressed:IE_Released,Down?1.f:0.f));};
    if(TestStep>=16&&TestStep<=27){Aim();ReadInput(Delta);}
    switch(TestStep) {
    case 0:
        if(TestTime<2)return;
        Check(GetController()&&Cast<AStarterHUD>(Cast<APlayerController>(GetController())->GetHUD()),TEXT("Starter character possessed and HUD active"));
        {
            const auto Prev=PropColliders;
            Sync();
            Check(Prev.Num()>0&&Prev==PropColliders,TEXT("Reused unchanged furniture colliders"));
        }
        Check(TerrainColliders.Num()==16&&PropColliders.Num()==1,TEXT("Starter terrain and free pot collision built"));
        Check(IConsoleManager::Get().FindConsoleVariable(TEXT("r.AntiAliasingMethod"))->GetInt()==1,TEXT("Foliage and wings use spatial antialiasing"));
        Check(IConsoleManager::Get().FindConsoleVariable(TEXT("r.MotionBlurQuality"))->GetInt()==0,TEXT("Movement blur disabled"));
        Check(Batches.Num()>=80,TEXT("Botanical stage meshes available"));
        Place(FVector(-800,850,92));GetCharacterMovement()->MaxWalkSpeed=320;TestStartX=GetActorLocation().X;Next();break;
    case 1:
        if(TestTime<1.5f){AddMovementInput(FVector::ForwardVector,1);return;}
        Check(GetActorLocation().X-TestStartX>400&&GetActorLocation().X-TestStartX<505,TEXT("Walking travels at Godot 3.2 m/s"));
        Place(FVector(-800,850,92));GetCharacterMovement()->MaxWalkSpeed=550;TestStartX=GetActorLocation().X;Next();break;
    case 2:
        if(TestTime<1.2f){AddMovementInput(FVector::ForwardVector,1);return;}
        Check(GetActorLocation().X-TestStartX>530&&GetActorLocation().X-TestStartX<680,TEXT("Sprint travels at Godot 5.5 m/s"));
        Place(FVector(-500,850,92));TestTicks=0;TestPeak=0;Next();break;
    case 3:
        TestPeak=FMath::Max(TestPeak,float(GetActorLocation().Z));
        if(TestTicks==0&&TestTime>.1){Jump();TestTicks=1;}
        if(TestTicks==1&&TestTime>.32){StopJumping();Jump();TestTicks=2;}
        if(TestTicks==2&&TestTime>.55){StopJumping();Jump();TestTicks=3;}
        if(TestTime<2.2f)return;
        Check(TestPeak>240&&TestPeak<340,TEXT("Double jump rises and rejects a third jump"));
        Check(GetCharacterMovement()->IsMovingOnGround()&&JumpCurrentCount==0,TEXT("Landing restores the jump count"));StopJumping();
        Place(FVector(-330,-83,92));GetCharacterMovement()->MaxWalkSpeed=320;Next();break;
    case 4:
        if(TestTime<1.2){AddMovementInput(FVector::ForwardVector,1);return;}
        Check(GetActorLocation().X>-200&&GetActorLocation().X<-168,TEXT("Capsule cannot walk through the birdbath"));
        Place(FVector(-845,650,92));TestPeak=0;Next();break;
    case 5:
        TestPeak=FMath::Max(TestPeak,float(GetActorLocation().Z));
        if(TestTime<1.15){AddMovementInput(FVector::ForwardVector,1);return;}
        Check(GetActorLocation().X>-540&&TestPeak>113,TEXT("Character climbs the shallow practice ramp"));
        Place(FVector(-500,650,92));TestPeak=0;Next();break;
    case 6:
        TestPeak=FMath::Max(TestPeak,float(GetActorLocation().Z));
        if(TestTime<1.1){AddMovementInput(FVector::ForwardVector,1);return;}
        Check(GetActorLocation().X>-210&&TestPeak>115,TEXT("Character steps over the three practice steps"));
        Place(FVector(-750,-400,92));Garden.New(false);Seed=1;
        Check(Do(1,-500,-400)&&Do(1,-420,-400),TEXT("Plant tool creates two cosmos in the sunny bed"));
        Check(!Do(1,-500,-400),TEXT("Plant tool rejects occupied layer"));
        Check(Do(2,-460,-400),TEXT("Water tool wets soil and fills reserves"));
        Check(Save(),TEXT("First starter save written"));
        TestShot(TEXT("StarterYoung"),FVector(-740,-350,185),FVector(-455,-390,35));Next();break;
    case 7:
        Garden.Morning();Changed(true);
        Check(FMath::IsNearlyEqual(Garden.Current.Plants[3].Age,1.2f),TEXT("Morning applies the original wet soil growth rate"));
        Check(Growth.Shown[3]<Fraction(Garden.Current.Plants[3]),TEXT("Growth animation starts from the previous displayed age"));
        TestShot(TEXT("StarterGrowing"),FVector(-740,-350,185),FVector(-455,-390,35));Next();break;
    case 8:
        if(TestTime<6.2)return;
        Check(FMath::IsNearlyEqual(Growth.Shown[3],Fraction(Garden.Current.Plants[3])),TEXT("Smooth growth reaches the exact model value"));
        for(int N=0;N<36&&!Garden.Ready(Garden.Current.Plants[3]);++N){Do(2,-460,-400);Garden.Morning();}
        Sync();Check(Garden.Ready(Garden.Current.Plants[3])&&Garden.Ready(Garden.Current.Plants[4]),TEXT("Care loop reaches maturity without accelerated prototype rates"));
        TestShot(TEXT("StarterMature"),FVector(-740,-350,185),FVector(-455,-390,35));Next();break;
    case 9: {
        Check(Do(4,-460,-400)&&Garden.Current.Basket[1]==2,TEXT("Gather fills the basket with both mature cosmos"));
        Check(!Do(4,-460,-400)&&Garden.Current.Basket[1]==2,TEXT("Repeat gather cannot duplicate produce"));
        Check(Garden.Current.Plants[3].Age==2.5f,TEXT("Gather removes 1.5 days of maturity for regrowth"));
        Check(Do(3,-500,-400)&&Garden.Current.Plants[3].Pruned==1&&Garden.Current.Plants[3].Stress<.46f,TEXT("Pruning relieves stress and changes the rendered plant"));
        MenuAction(TEXT("deliver"));Check(Garden.Current.Orders==1&&Garden.Current.Coins==104,TEXT("Basket menu delivers Hazel's first order"));
        Seed=20;Check(Do(1,-700,-410),TEXT("Plant tool fills a compact container"));const int UID=Garden.Current.Plants.back().UID;
        Place(FVector(-850,-350,92));Do(5,-700,-410);Target=FVector(-700,-300,0);BuildYaw=90;
        Check(Action()&&Garden.Current.Plants.back().Y==-300,TEXT("Move tool carries a pot and its living plant"));Sync();
        Check(Do(6,-700,-300)&&Garden.Current.Stored.size()==1,TEXT("Packing a planted pot stores the plant"));
        StoredIndex=0;Target=FVector(-550,-100,2);Check(Action()&&Garden.Current.Plants.back().UID==UID,TEXT("Stored plant replants with the same identity"));Sync();
        const auto Before=Encode(Garden.Current);Menu=true;MenuAction(TEXT("buy1"));Target=FVector(-500,-400,2);Reach=true;
        Check(!Action()&&Encode(Garden.Current)==Before,TEXT("Invalid shop placement spends nothing"));Cancel();Check(Encode(Garden.Current)==Before,TEXT("Cancelling purchase changes no state"));
        Menu=true;MenuAction(TEXT("buy1"));Target=FVector(500,400,0);Reach=true;Check(Action()&&Garden.Current.Coins==59,TEXT("Chair placement charges the exact price"));Changed();
        Place(FVector(300,400,92));GetCharacterMovement()->MaxWalkSpeed=320;Next();break;
    }
    case 10:
        if(TestTime<1.1){AddMovementInput(FVector::ForwardVector,1);return;}
        Check(GetActorLocation().X>410&&GetActorLocation().X<442,TEXT("Purchased chair blocks the character"));
        Do(5,500,400);Target=FVector(650,400,0);BuildYaw=45;Check(Action(),TEXT("Purchased chair can be rotated and moved"));Changed();
        Check(Do(6,650,400)&&Garden.Current.Coins==104,TEXT("Packing refunds the chair in full"));
        // Exercise every shop object through the same placement/render/packing route.
        Garden.Current.Coins=500;
        for(int K=0;K<ObjectCount;++K){
            Menu=true;MenuAction(FName(*FString::Printf(TEXT("buy%d"),K)));
            Target=FVector(4890,2800,0);BuildYaw=0;Reach=true;
            Check(Action(),TEXT("Shop object purchases on valid lawn"));Sync();
            for(const auto& Prop:Garden.Current.Props){
                const FName Tag(*FString::Printf(TEXT("Prop%d"),Prop.UID));
                Check(PropColliders.ContainsByPredicate([&](const auto* C){return C->ComponentHasTag(Tag);}),
                    TEXT("Shop collision matches placed object"));
            }
            Check(Do(6,4890,2800),TEXT("Shop object packs safely"));
        }
        Check(Garden.Current.Coins==500,TEXT("All shop refunds balance"));
        Garden.Current.Coins=104;
        Menu=true;MenuAction(TEXT("buy1"));Target=FVector(650,400,0);Reach=true;Check(Action(),TEXT("Chair retained for the starter garden"));Changed();
        OpenMenu(1);TestShot(TEXT("StarterShop"),FVector(420,230,190),FVector(650,400,70));Next();break;
    case 11: {
        if(Menu)OpenMenu();Place(FVector(350,-500,92));
        Check(Do(8,490,-560)&&Do(8,490,-560),TEXT("Hoe raises the bounded practice square"));
        Check(!Do(8,490,-560),TEXT("Hoe prevents unsafe neighbouring height differences"));
        FHitResult Hit;FCollisionQueryParams Params;Params.AddIgnoredActor(this);
        Check(GetWorld()->LineTraceSingleByChannel(Hit,FVector(490,-560,200),FVector(490,-560,-50),ECC_Visibility,Params)&&FMath::IsNearlyEqual(float(Hit.ImpactPoint.Z),20.f,.2f),TEXT("Terrain collision matches the raised visual surface"));
        Check(Do(7,400,-100)&&Garden.OnPath(400,-100),TEXT("Rake makes a protected path and earns petals"));
        const auto Before=Encode(Garden.Current);Check(Garden.Undo()&&!Garden.OnPath(400,-100),TEXT("Undo restores terrain/path state and economy"));Garden.Rake(400,-100);Check(Encode(Garden.Current)==Before,TEXT("Repeating undone action gives identical state"));Sync();
        Check(Save(),TEXT("Progress save creates a valid previous backup"));
        const auto Saved=Encode(Garden.Current);Garden.Morning();Check(Save(),TEXT("Subsequent save updates backup"));
        Check(FFileHelper::SaveStringToFile(TEXT("damaged-test-save"),*SaveFile),TEXT("Disposable damaged-save fixture written"));
        Check(!Save()&&ProtectSave,TEXT("Invalid existing save is protected from overwrite"));
        Check(RestoreBackup()&&Encode(Garden.Current)==Saved,TEXT("Backup recovery restores exact progress"));
        FString Original;FFileHelper::LoadFileToString(Original,*(SaveFile+TEXT(".replaced")));Check(Original==TEXT("damaged-test-save"),TEXT("Recovery retains the replaced file"));
        FString Bytes;State Loaded;FFileHelper::LoadFileToString(Bytes,*SaveFile);Check(Decode(TCHAR_TO_UTF8(*Bytes),Loaded)&&Encode(Loaded)==Saved,TEXT("Fresh decoder reloads the saved garden exactly"));
        Garden.Current=Loaded;Sync();MenuAction(TEXT("motion"));Check(Garden.Current.ReducedMotion,TEXT("Reduced-motion preference is applied"));MenuAction(TEXT("motion"));
        Place(FVector(-80,-280,92));Sit();Check(Seated&&GetCharacterMovement()->MovementMode==MOVE_None,TEXT("Bench sitting stops movement"));Check(Eye->GetComponentLocation().Z<140,TEXT("Sitting lowers the viewpoint to seated eye height"));Sit();Check(!Seated&&GetCharacterMovement()->MovementMode==MOVE_Walking,TEXT("Standing restores character movement"));
        TestShot(TEXT("StarterTerrain"),FVector(300,-780,320),FVector(570,-470,0));Next();break;
    }
    case 12:
        Garden.Current.Rain=true;Garden.Current.Dusk=false;Sync();TestShot(TEXT("StarterRain"),FVector(-800,-680,260),FVector(-280,-340,60));Next();break;
    case 13:
        Garden.Current.Rain=false;Garden.Current.Dusk=true;Sync();TestShot(TEXT("StarterDusk"),FVector(-630,290,205),FVector(20,-85,80));Next();break;
    case 14:
        OpenMenu(3);TestShot(TEXT("StarterGuide"),FVector(-700,-300,220),FVector(-450,-390,30));Next();break;
    case 15:
        Key(EKeys::Tab,true);Next();break;
    case 16:
        if(TestTime<.15)return;Check(!Menu,TEXT("Tab input closes the garden book"));Key(EKeys::Tab,false);Key(EKeys::Nine,true);Next();break;
    case 17:
        if(TestTime<.15)return;Check(Tool==8,TEXT("Number-key input selects the hoe"));Key(EKeys::Nine,false);Key(EKeys::R,true);Next();break;
    case 18:
        if(TestTime<.15)return;Check(!HoeRaise,TEXT("R input switches the hoe direction"));Key(EKeys::R,false);Key(EKeys::Two,true);Next();break;
    case 19:
        if(TestTime<.15)return;Check(Tool==1,TEXT("Number-key input selects planting"));Key(EKeys::Two,false);Key(EKeys::LeftControl,true);Place(FVector(-800,850,92));PC->SetControlRotation(FRotator::ZeroRotator);Next();break;
    case 20:
        if(TestTime<.4)return;Check(GetCharacterMovement()->MaxWalkSpeed==90&&Eye->GetRelativeLocation().Z<0,TEXT("Ctrl input kneels and slows movement"));Key(EKeys::LeftControl,false);Key(EKeys::W,true);TestStartX=GetActorLocation().X;Next();break;
    case 21:
        if(TestTime<1)return;Check(GetActorLocation().X-TestStartX>240,TEXT("W input moves the character through the real control handler"));Key(EKeys::W,false);Key(EKeys::Tab,true);Next();break;
    case 22:
        if(TestTime<.15)return;Check(Menu,TEXT("Tab input opens the garden book"));Key(EKeys::Tab,false);
        Cast<AStarterHUD>(PC->GetHUD())->NotifyHitBoxClick(TEXT("tab0"));Cast<AStarterHUD>(PC->GetHUD())->NotifyHitBoxClick(TEXT("seed24"));
        Check(!Menu&&Tool==1&&Seed==24,TEXT("HUD button events select seeds and resume control"));Next();break;
    case 23:
        Place(FVector(-750,-400,92));PC->SetControlRotation((FVector(-600,-400,2)-Eye->GetComponentLocation()).Rotation());Seed=0;Key(EKeys::LeftMouseButton,true);Next();break;
    case 24:
        if(TestTime<.8)return;Check(Garden.Current.Plants.size()==7,TEXT("Held mouse input plants once on traced soil without duplicates"));Key(EKeys::LeftMouseButton,false);Key(EKeys::Three,true);Next();break;
    case 25:
        if(TestTime<.15)return;Check(Tool==2&&Reach,TEXT("Water key and world trace select reachable soil"));Key(EKeys::Three,false);Key(EKeys::LeftMouseButton,true);Next();break;
    case 26:
        if(TestTime<.8)return;Check(Garden.Current.Plants.back().Water==2,TEXT("Held mouse input waters the targeted plant"));Key(EKeys::LeftMouseButton,false);Key(EKeys::Tab,true);Next();break;
    case 27:
        if(TestTime<.15)return;Check(Menu,TEXT("Menu remains usable after gardening inputs"));Key(EKeys::Tab,false);Next();break;
    case 28: {
        Check(TestScreens==8,TEXT("All eight starter screenshots captured"));
        Menu=false;Quiet=true;Garden.New();Sync();
        Check(Garden.Current.Plants.size()==924&&Garden.Current.Props.size()==28,TEXT("307 beds plus wild plants and moveable furnishings"));
        const auto Encoded=Encode(Garden.Current);State Restored;Check(Decode(Encoded,Restored)&&Encode(Restored)==Encoded,TEXT("Expanded garden round-trips through the save format"));
        TestShot(TEXT("CollectionOverview"),FVector(-2700,-2200,2200),FVector(0,0,20));Next();break;
    }
    case 29:
        TestShot(TEXT("CollectionWalk"),FVector(-1300,-1000,170),FVector(300,-1250,80));Next();break;
    default:
        if(TestStep>=30&&TestStep<50){const int I=TestStep-30,K=NewSpeciesStart+I;const auto B=Exhibit(I);FHitResult GroundHit;FCollisionQueryParams GroundParams;GroundParams.AddIgnoredActor(this);Check(GetWorld()->LineTraceSingleByChannel(GroundHit,FVector(B.X,B.Y,80),FVector(B.X,B.Y,-20),ECC_Visibility,GroundParams)&&FMath::IsNearlyEqual(float(GroundHit.ImpactPoint.Z),2.f,.1f),TEXT("Expanded specimen bed has walkable soil collision"));int N=0;for(const auto& Plant:Garden.Current.Plants)if(Plant.Kind==K)++N;
            Check(N==3,*FString::Printf(TEXT("Three growth stages present: %s"),UTF8_TO_TCHAR(Zend::PlantNames[K])));
            if(K<GroveStart&&Zend::PlantHasStem[Looks[K].Parent])Check(GetBatch(TEXT("Plant:")+FString(UTF8_TO_TCHAR(Zend::PlantKeys[Looks[K].Parent]))+TEXT("Stem"))->GetInstanceCount()>0,TEXT("Woody specimen has its mature stem"));
            const float H=Profiles[K].Height*100;const FVector Subject(B.X,B.Y,H*.35f);TestShot(*FString::Printf(TEXT("Collection%02d"),K),Subject+FVector(I<10?-440:-360,-400,FMath::Max(160.f,H*.65f)),Subject);Next();break;
        }
        if(TestStep>=50&&TestStep<55){Quiet=false;OpenMenu(0);auto* UI=Cast<AStarterHUD>(PC->GetHUD())->Interface.Get();Check(UI!=nullptr,TEXT("Original-style Slate interface is attached"));if(!UI){Next();break;}
            if(TestStep==50){UI->Activate(TEXT("info124"));UI->Activate(TEXT("route95"));Check(!Menu,TEXT("Directions close the journal and lead into the garden"));OpenMenu(0);UI->Activate(TEXT("route95"));OpenMenu(0);UI->Filter(TEXT(""));Check(UI->VisiblePlants()==307,TEXT("All 307 plant photo cards are browsable"));}
            if(TestStep==51){UI->Filter(TEXT("hydrangea"));Check(UI->VisiblePlants()==1,TEXT("Plant photo search is case insensitive"));UI->Activate(TEXT("fav26"));Check((Garden.Current.Favourites&(uint64_t(1)<<26))!=0,TEXT("Favourite photo card updates persistent preference"));}
            if(TestStep==52){UI->Filter(TEXT(""),TEXT("Favourites"));Check(UI->VisiblePlants()==1,TEXT("Favourites collection filters the seed cards"));}
            if(TestStep==53)UI->Activate(TEXT("info26"));
            if(TestStep==54){UI->Activate(TEXT("seed44"));Check(!Menu&&Seed==44&&Tool==1,TEXT("Original photo card selects the final new species for planting"));OpenMenu(2);}
            TestShot(*FString::Printf(TEXT("Interface%d"),TestStep-50),FVector(-1150,-900,230),FVector(-250,100,60));Next();break;
        }
        if(TestStep>=55&&TestStep<184){
            Menu=false;Quiet=true;const int Frame=TestStep-55;
            const auto B=Exhibit(5);const FVector Subject(B.X+155,B.Y-45,55);
            Environment->WindOverride=7.f+Subject.X*.0014f+Subject.Y*.0006f+Frame/16.f;
            TestShot(*FString::Printf(TEXT("WindFrame%03d"),Frame),Subject+FVector(52,-199,40),Subject);Next();break;
        }
        if(TestStep==184){
            Environment->WindOverride=0;
            Check(Garden.PlantAt(1,-500,-400),TEXT("Close-up cosmos planted in sunny soil"));
            Garden.Current.Plants.back().Age=Profiles[1].Days*.5f;Sync();
            Check(GetBatch(TEXT("Plant:CosmosDevelopingLeaf"))->GetInstanceCount()==2&&GetBatch(TEXT("Plant:CosmosYoungLeaf"))->GetInstanceCount()==1,TEXT("Half-grown flower has one solid form"));
            Check(!Garden.CanPlant(1,-625,-390),TEXT("Bed sign reserves leaf clearance"));
            Check(!Garden.CanPlant(1,-1570,-400),TEXT("Living pumpkin reserves fruit clearance"));
            TestShot(TEXT("HalfGrown"),FVector(-407,-435,74),FVector(-500,-400,28));Next();break;
        }
        if(TestStep==185){
            Garden.Current.Plants.back().Age=Profiles[1].Days*.84f;Sync();
            Check(GetBatch(TEXT("Plant:CosmosLeaf"))->GetInstanceCount()==1,TEXT("Nearly mature cosmos has no ghost adult"));
            TestShot(TEXT("Petals"),FVector(-445,-442,84),FVector(-500,-400,47));Next();break;
        }
        if(TestStep==186){TestShot(TEXT("PathStudy"),FVector(-837,78,102),FVector(-519,42,4));Next();break;}
        if(TestStep==187){TestShot(TEXT("FruitStudy"),FVector(-1450,-540,93),FVector(-1560,-445,17));Next();break;}
        if(TestStep==188){
            // Sample a real pass between the bath and pergola, with moving wings.
            Environment->Departure=FVector(-95,-38,99.5);Environment->Landing=FVector(244,130,270);
            Environment->Stop=-2;Environment->Rest=10;Environment->Flight=.30f;
            const FVector Focus=FMath::Lerp(Environment->Departure,Environment->Landing,.47)+FVector(0,0,116);
            TestShot(TEXT("WrenFlight"),Focus+FVector(40,-90,5),Focus);Next();break;
        }
        if(TestStep>=189&&TestStep<476){
            const int I=InnerCount+TestStep-189,K=ExhibitKind(I);
            const auto B=Exhibit(I);
            FHitResult Ground; FCollisionQueryParams Params; Params.AddIgnoredActor(this);
            const FVector Center(B.X,B.Y,0);
            Check(GetWorld()->LineTraceSingleByChannel(Ground,Center+FVector(0,0,80),Center-FVector(0,0,20),ECC_Visibility,Params)&&FMath::IsNearlyEqual(float(Ground.ImpactPoint.Z),2.f,.1f),TEXT("Outer bed has walkable collision"));
            int Mask=0;
            for(const auto& Plant:Garden.Current.Plants)if(!Plant.Wild&&Plant.Kind==K&&BedIndex(Plant.X,Plant.Y)==I+3)Mask|=1<<Zend::GrowthStage(Fraction(Plant));
            Check(Mask==7,TEXT("Young, developing and mature specimens in the right bed"));
            const FString Base=TEXT("Plant:")+FString(UTF8_TO_TCHAR((K>=GroveStart?GroveKeys[K-GroveStart]:Zend::PlantKeys[Looks[K].Parent])));
            for(const TCHAR* Stage:{TEXT("Young"),TEXT("Developing"),TEXT("")}){
                const FString Model=OccupiedForm(Base+Stage);
                auto* Leaf=GetBatch(Model+TEXT("Leaf"));
                Check(Leaf&&Leaf->GetInstanceCount()>0,TEXT("Living plant rendered"));
                if(K<GroveStart&&Zend::PlantHasStem[Looks[K].Parent])Check(GetBatch(Model+TEXT("Stem"))->GetInstanceCount()>0,TEXT("Woody companion rendered"));
            }
            const float H=Profiles[K].Height*100;
            FVector Focus=Center+FVector(0,0,H*.405f);
            FVector Offset(-B.Width*.16,-FaceSide(I)*FMath::Max(B.Width*.47f,H*1.18f),FMath::Max(B.Width*.36f,H*.88f));
            if(K>=GroveStart){
                // Keep the lens in the clear aisle even for a redwood. A
                // steeper pitch keeps the other row behind the camera.
                const bool Tall=Profiles[K].Layer==3;
                Eye->SetFieldOfView(Tall?81:67);
                Focus.Z=H*(Tall?.57f:.49f);
                const float Span=Tall?FMath::Max(350.f,H*.90f):FMath::Max(218.f,H*1.06f);
                Offset=FVector(-.04*Span,(Tall?1:-1)*FaceSide(I)*FMath::Min(Span,715.f),
                               Tall?FMath::Max(225.f,H*.91f):FMath::Max(132.f,H*.8f));
            }else if(K>=Zend::PlantCount&&Profiles[K].Layer==3){
                // Look into the orchard across the flower beds instead of
                // placing the lens inside the trees one row behind it.
                Offset=FVector(-.21*H,B.Y<-2800?-1.43*H:1.43*H,.43*H);
            }
            TestShot(*FString::Printf(TEXT("HomeBed%03d"),K),Focus+Offset,Focus);Next();break;
        }
        if(TestStep==476){Eye->SetFieldOfView(76);TestShot(TEXT("HomeAerial"),FVector(-4800,-5800,8300),FVector(0,0,80));Next();break;}
        if(TestStep==477){TestShot(TEXT("WillowWater"),FVector(2920,-210,165),FVector(3360,0,36));Next();break;}
        if(TestStep==478){TestShot(TEXT("WorkTable"),FVector(4690,620,189),FVector(4850,660,90));Next();break;}
        if(TestStep==479){TestShot(TEXT("FernHollow"),FVector(-4430,-600,169),FVector(-4850,450,75));Next();break;}
        if(TestStep>=480&&TestStep<=482){
            Quiet=false;Menu=false;MessageTime=0;Tool=1;Seed=45;
            if(TestStep>480)Cast<AStarterHUD>(PC->GetHUD())->Interface->Activate(TEXT("layout"));
            TestShot(*FString::Printf(TEXT("Layout%d"),TestStep-480),FVector(-1190,-1640,169),FVector(-280,-1170,65));Next();break;
        }
        if(TestStep==483){
            OpenMenu(0);auto* UI=Cast<AStarterHUD>(PC->GetHUD())->Interface.Get();
            UI->Filter(TEXT(""),TEXT("Mushrooms"));Check(UI->VisiblePlants()==20,TEXT("All twenty fungi have original portraits"));
            UI->Activate(TEXT("fav124"));Check(Garden.Current.Favourite(124),TEXT("Final favourite is independent of lower IDs"));
            TestShot(TEXT("FungiJournal"),FVector(-4550,-1300,167),FVector(-2850,-1160,40));Next();break;
        }
        if(TestStep>=484&&TestStep<508){
            Quiet=true;Menu=false;const int N=TestStep-484;
            // Replay matching camera pans with and without stochastic penumbra and AO.
            if(N%12==0){
                const bool Previous=N==0;
                FilterSpeckles(!Previous);
                Check(VisibilityPass!=INDEX_NONE&&SpeckleFilter!=Previous,TEXT("Starter camera switches the spatial visibility pass"));
                for(const TCHAR* VariableName:{TEXT("r.Shadow.Virtual.SMRT.RayCountDirectional"),TEXT("r.Shadow.Virtual.SMRT.RayCountLocal"),TEXT("r.Lumen.ScreenProbeGather.ShortRangeAO")}){
                    auto* C=IConsoleManager::Get().FindConsoleVariable(VariableName);
                    Check(C!=nullptr,TEXT("Noise control exists in this renderer"));
                    if(C){if(Previous)Check(C->GetInt()==0,TEXT("Spatial shadow defaults loaded"));C->Set(Previous?(FString(VariableName).Contains(TEXT("AO"))?1:8):0,ECVF_SetByConsole);}
                }
            }
            TestShot(*FString::Printf(TEXT("Sweep%02d"),N),FVector(-725,-435,138),FVector(-460,-510+(N%12)*16,36));Next();break;
        }
        if(TestStep!=508)break;
        {
        Check(TestScreens==488,TEXT("Core, collection, interface, wind and detail frames captured"));
        const FString Report=FString::Printf(TEXT("{\"checks\":%d,\"failures\":%d,\"screenshots\":%d,\"engine\":\"5.9\"}\n"),TestChecks,TestFailures,TestScreens);
        FFileHelper::SaveStringToFile(Report,*(TestFolder/TEXT("starter-results.json")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        UE_LOG(LogTemp,Display,TEXT("Starter ready. %d checks, %d failures, %d screenshots."),TestChecks,TestFailures,TestScreens);
        ++TestStep;FPlatformMisc::RequestExit(false);break;
    }
    }
}

// Drive the same foreground components as the player. This mode uses a
// disposable save, deterministic 24 Hz poses and no camera motion blur.
void AStarterCharacter::CloseWork(){
    constexpr int Hold=48,Sequence=8*Hold,Duration=60;
    constexpr int Plants[]={3,35,22,38,115,9};
    const int Frame=TestStep++;
    const float T=Frame/24.f;
    Environment->WindOverride=T*.35f;
    auto Specimen=[&](int Kind){
        Garden.New(false);Garden.Current.Plants.clear();
        Plant P;P.Kind=Kind;P.UID=145;P.Age=Profiles[Kind].Days;P.Y=-1250;
        Garden.Current.NextUID=146;Garden.Current.Plants.push_back(P);
        AimUID=0;AimShoot=-1;Reach=false;
        Sync();
    };
    auto Tip=[this](int Index){
        const auto& P=Garden.Current.Plants[0];
        const auto& S=BranchLine(P,Index);
        return ShootPoint(0,S.Tip,MaturePose(0));
    };
    if(Frame==0){
        Eye->SetFieldOfView(70);Quiet=false;Menu=false;Layer=-1;
        SetTool(3);Precision=true;
        for(int Kind=0;Kind<VarietyCount;++Kind){
            Specimen(Kind);
            const auto& P=Garden.Current.Plants.front();
            const FVector End=Tip(0),From=End+FVector(-73,-16,42);
            AimShootAt(From,(End-From).GetSafeNormal(),570);
            const int Branch=AimShoot;
            const bool Selected=AimUID==P.UID&&Branch>=0;
            if(!Selected)UE_LOG(LogTemp,Error,TEXT("Missing pick on species %d"),Kind);
            Check(Selected,TEXT("Catalogue selection"));
            if(!Selected)continue;
            Check(Action()&&P.Trim==(1u<<Branch),TEXT("Catalogue snip"));
            for(const auto& Key:FormKeys[PlantForm(P)*3+2]){
                const auto& Data=Batches[Key]->PerInstanceSMCustomData;
                Check(Data.Num()==PlantData&&Data[2]==float(P.Trim&16383u)&&Data[3]==float(P.Trim>>14)&&Data[4]==0,
                      TEXT("One-instance update reached every organ"));
            }
            AimShootAt(From,(End-From).GetSafeNormal(),570);
            Check(AimShoot!=Branch,TEXT("Do not pick the removed organ"));
        }
        Specimen(41);SetTool(1);
    }
    if(Frame<Sequence){
        const int Slot=Frame/Hold,Local=Frame%Hold;
        if(!Local)SetTool(Slot+1);
        const FVector From(-155+29*FMath::Sin(.48f*T),-1250+52*FMath::Cos(.39f*T),129+5*FMath::Cos(T*.62f));
        const FVector Focus(0,-1250,30+11*FMath::Cos(T*.79f));
        TestShot(*FString::Printf(TEXT("Gear%03d"),Frame),From,Focus);
        GetCharacterMovement()->Velocity=FVector(105+33*FMath::Sin(T),0,0);
        if(Local==17){UseTime=1;PourSpot=FVector(0,-1250,3);}
        Carry(1.f/24);
        if(Local==28){
            Check(HeldTool==Slot+1&&Raise==1,TEXT("Held the intended tool"));
            Check(Gloves.Num()==(HeldTool>=7?2:1)&&Sleeves.Num()==Gloves.Num(),TEXT("Correct number of working hands"));
            for(int S=0;S<Gloves.Num();++S){
                Check(Gloves[S]->IsVisible()&&Gloves[S]->GetStaticMesh()&&Sleeves[S]->IsVisible()&&Sleeves[S]->GetStaticMesh(),TEXT("Loaded glove and forearm"));
                const FVector Wrist=Gloves[S]->GetRelativeTransform().TransformPosition(FVector(-5.9,3.61,1.96));
                Check(Wrist.Equals(Sleeves[S]->GetRelativeLocation(),.001),TEXT("Wrist stays in cuff"));
            }
        }
    }else if(Frame<Sequence+Duration*int(UE_ARRAY_COUNT(Plants))){
        const int Index=(Frame-Sequence)/Duration,Local=(Frame-Sequence)%Duration;
        const int Kind=Plants[Index];
        if(!Local){
            Specimen(Kind);SetTool(3);Precision=true;MessageTime=0;
            Carry(.2f);Carry(.2f);
            Eye->SetFieldOfView(68);
        }
        const FVector Centre(0,-1250,PlantZ(Garden.Current.Plants[0])+Profiles[Kind].Height*52.);
        const FVector Subject=Tip(0);
        const double D=FMath::Clamp(Profiles[Kind].Height*100.,35.,125.);
        const FVector From=Centre+FVector(-D*1.32,-D*.46,D*.82);
        const FVector Focus=FMath::Lerp(Centre,Subject,.58);
        if(Local>=9&&Local<=32){
            AimShootAt(From,(Subject-From).GetSafeNormal(),570);
            if(Local==32){
                Check(AimUID==145&&Action(),TEXT("Portrait cut"));
                UseTime=1;
            }
        }
        TestShot(*FString::Printf(TEXT("Snip%03d"),Frame-Sequence),From,Focus);
        Carry(1.f/24);
    }else{
        Check(TestScreens==Frame,TEXT("Complete tool and snip sequences"));
        UE_LOG(LogTemp,Display,TEXT("Close work complete. %d checks, %d screenshots, %d failures."),TestChecks,TestScreens,TestFailures);
        FPlatformMisc::RequestExit(false);
    }
}

// Deterministic poses for video capture. The garden save remains in the
// isolated replay directory. Use the live aim, inventory and equipment code.
void AStarterCharacter::GardenTour()
{
    const int Frame=TestStep++;
    const float Delta=1.f/24;
    const float T=Frame*Delta;
    Environment->WindOverride=T*.44f;
    if(!Frame){
        Garden.New();Sync();
        MenuAction(TEXT("view"));SetTool(2);
        Check(Garden.Current.ThirdPerson,TEXT("Choose third person"));
        for(int K=125;K<VarietyCount;++K){
            const auto& P=Garden.Current.Plants[5+K*3];
            const auto& Form=FormKeys[PlantForm(P)*3+2];
            const int* Slot=ShootSlots.Find(P.UID);
            Check(P.Kind==K&&Slot&&!Form.IsEmpty()&&Batches[Form[0]]->PerInstanceSMCustomData[*Slot*PlantData+15]==Looks[K].Red,
                  TEXT("New mature variety uses the intended parent and pigment"));
        }
    }
    auto Shot=[&](const TCHAR* Prefix,int I,FVector At,FVector Look,float Lens){
        Eye->SetFieldOfView(Lens);
        TestShot(*FString::Printf(TEXT("%s%03d"),Prefix,I),At,Look);
        Eye->SetWorldRotation((Look-At).Rotation());
        MessageTime=0;
    };
    if(Frame<120){
        const double F=Frame/119.;
        const FVector At(-1020+F*1270,1800,162);
        Shot(TEXT("Walk"),Frame,At,At+FVector(900,37,-187),72);
        GetCharacterMovement()->Velocity=FVector(256,0,0);
        if(Frame==62)MenuAction(TEXT("hands"));
        if(Frame==75)SetTool(7);
        Carry(Delta);
        if(Frame==99)Check(BodyShown&&BareGrip&&Gloves.Num()==2&&Outfit.Num()>=12,TEXT("Body walks with a two-handed tool"));
    }else if(Frame<312){
        const int I=Frame-120;
        if(!I)MenuAction(TEXT("view"));
        if(!(I%24))SetTool(I/24+1);
        const FVector At(1410+FMath::Sin(T)*15,-441+14*FMath::Cos(T),142);
        Shot(TEXT("Harvest"),I,At,FVector(1650,-410,56),69);
        if(I%24==10){UseTime=1;PourSpot=FVector(1610,-398,4);}
        Carry(Delta);
        if(I%24==14){
            Check(!BodyShown&&BareGrip&&HeldTool==1+I/24,TEXT("Bare hands equipped"));
            for(auto* Hand:Gloves)Check(Hand->GetStaticMesh()&&Hand->GetStaticMesh()->GetName().Contains(TEXT("Bare")),TEXT("Bare mesh in each grip"));
        }
    }else if(Frame<396){
        const int I=Frame-312;
        if(!I){
            Garden.New(false);Garden.Current.Plants.clear();
            Plant Tree;Tree.Kind=77;Tree.UID=144;Tree.Age=Profiles[77].Days;Tree.Y=-1250;
            Garden.Current.NextUID=145;Garden.Current.Plants.push_back(Tree);
            Garden.Current.Bare=true;Sync();SetTool(3);Precision=true;AlongBranch=true;
            Equip(3);Raise=1;AimUID=0;AimShoot=-1;
        }
        auto& P=Garden.Current.Plants[0];
        const auto& S=BranchLine(P,0);
        auto World=[&](const float* V){return MaturePose(0).TransformPosition(FVector(V[0],V[1],V[2]));};
        const FVector Tip=World(S.Tip),Base=World(S.Base);
        const double F=I<42?.87-.17*FMath::Min(1.,I/28.):.61-.26*FMath::Min(1.,(I-42)/20.);
        const FVector Point=FMath::Lerp(Base,Tip,F);
        const FVector From=Point+FVector(-178,-69,22);
        Shot(TEXT("Branch"),I,From,Point,54);
        if(I<30||(I>=42&&I<64)){
            AimShootAt(From,(Point-From).GetSafeNormal(),570);
            if(I==29||I==63){
                const int J=AimShoot;
                Check(J==0&&FMath::Abs(AimKeep/255.-F)<.012,TEXT("Cursor projects onto the intended bough"));
                Check(Action()&&P.Stops[0]>0&&!P.Trim,TEXT("Shorten the same branch"));
                UseTime=1;
                State Copy;
                Check(Decode(Encode(Garden.Current),Copy)&&Copy.Plants[0].Stops==P.Stops,TEXT("Cut distance survives reload"));
            }
        }
        Carry(Delta);
    }else if(Frame<516){
        const int I=Frame-396;
        if(!I){Garden.New();Quiet=true;Precision=false;AlongBranch=false;Equip(0);Sync();}
        const double Angle=I*.006-.4;
        Shot(TEXT("Stream"),I,FVector(3350-128*FMath::Cos(Angle),128*FMath::Sin(Angle),137-18*FMath::Sin(Angle)),
             FVector(3350,0,8),60);
    }else if(Frame<696){
        const int I=Frame-516;
        const double F=(I%36)/35.;
        const int K=std::array<int,4>{133,164,202,222}[FMath::Min(3,I/36)];
        const auto& P=Garden.Current.Plants[5+K*3];
        const double H=Profiles[K].Height*100;
        const FVector Centre(P.X,P.Y,3+H*.49);
        const double D=FMath::Clamp(H*1.72,38.,215.);
        if(I<144)Shot(TEXT("Terrace"),I,Centre+FVector((F-.5)*.57*D,FaceSide(K)*.92*D,.55*D),Centre,53);
        else Shot(TEXT("Terrace"),I,FVector(4480,1550,526+112*F),FVector(9200,400+F*860,1550),54);
    }else{
        // Test independent pond placements, including an empty scene.
        const FVector Here=GetActorLocation();
        Ponds={FTransform(Here),FTransform(FRotator(0,60,0),Here+FVector(530,0,0))};
        Swim(1);
        for(auto* B:Carp)Check(B->GetInstanceCount()==2,TEXT("Both ponds have koi"));
        Ponds.Reset();Swim(1);
        for(auto* B:Carp)Check(B->GetInstanceCount()==0,TEXT("No fish remain after packing"));
        Check(TestScreens==696,TEXT("Captured every garden tour pose"));
        UE_LOG(LogTemp,Display,TEXT("Garden tour complete. %d checks, %d screenshots, %d failures."),TestChecks,TestScreens,TestFailures);
        FPlatformMisc::RequestExit(false);return;
    }
    Swim(Delta);
    if(Frame==436)Check(Carp.Num()==3&&Carp[2]->GetInstanceCount()==1,TEXT("Three patterned koi swim in Willow Water"));
}

// Camera studies in a disposable garden. Frame numbers are also the edit
// points used by Tools/arboretum_gallery.py. Leave the real save untouched.
void AStarterCharacter::ArboretumTour(){
    const int Frame=TestStep++;
    if(Frame>=768){
        Check(TestScreens==768,TEXT("Every plant portrait and panorama captured"));
        UE_LOG(LogTemp,Display,TEXT("Arboretum tour complete. %d screenshots, %d failures."),TestScreens,TestFailures);
        FPlatformMisc::RequestExit(false);
        return;
    }
    Quiet=true;Menu=false;
    Environment->WindOverride=7.2f+(Frame%192)/24.f;
    FVector At,Focus;
    if(Frame<576){
        // Height fraction of focal point, stand-off in plant heights and
        // inclination of the camera above the horizontal.
        struct Study { int Kind; double Centre,Distance,Tilt; };
        constexpr Study Studies[]={
            {252,.70,1.4,.31},{260,.56,1.89,.46},{256,.61,1.58,.43},{249,.60,1.86,.37},
            {284,.68,1.7,.39},{289,.72,1.61,.31},{237,.61,1.46,.17},{262,.63,1.57,.23},
            {303,.48,3.06,.51},{302,.47,2.97,.42},{278,.48,2.08,.64},{277,.55,1.89,.68}
        };
        const auto& View=Studies[Frame/48];
        const double Phase=(Frame%48)/47.;
        if(Frame%48==0){
            Garden.New(false);Garden.Current.Plants.clear();
            Plant Specimen;
            Specimen.Kind=View.Kind;Specimen.UID=Garden.Current.NextUID++;
            Specimen.Age=Profiles[Specimen.Kind].Days;Specimen.Y=-1250;
            Garden.Current.Plants.push_back(Specimen);
            Sync();
            Check(ShootCount(Specimen)>1&&ShootSlots.Contains(Specimen.UID),TEXT("Mature plant has selectable stems"));
        }
        const double Height=100.*Profiles[View.Kind].Height;
        Focus=FVector(0,-1250,Height*View.Centre+2);
        // Keep the long canopy arcs south of the drooping willow branches.
        const double Angle=(Frame>=192&&Frame<384?-.92:.16)+.65*(Phase-.5);
        At=Focus+FVector(-FMath::Cos(Angle),FMath::Sin(Angle),View.Tilt)*Height*View.Distance;
        Eye->SetFieldOfView(49);
    }else{
        if(Frame==576){Garden.New();Sync();}
        const bool East=Frame<672;
        const double T=((Frame-576)%96)/95.;
        At=East?FVector(-850+220*T,-1420,1870+145*T):FVector(170,-2110+275*T,1370+140*T);
        Focus=East?FVector(10950,2350+3400*T,3630):FVector(-9820,-3140-3030*T,3060);
        Eye->SetFieldOfView(46);
    }
    TestShot(*FString::Printf(TEXT("Study%03d"),Frame),At,Focus);
    Eye->SetWorldRotation((Focus-At).Rotation());
}
