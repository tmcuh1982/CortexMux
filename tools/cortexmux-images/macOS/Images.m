#import <Cocoa/Cocoa.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>
#import <ImageIO/ImageIO.h>

@interface Studio : NSObject <NSApplicationDelegate,NSTextViewDelegate>
@property(strong) NSWindow *window;
@property(strong) NSTextView *prompt;
@property(strong) NSImageView *preview;
@property(strong) NSButton *submit, *save;
@property(strong) NSPopUpButton *format, *steps;
@property(strong) NSTextField *status;
@property(strong) NSData *png, *reference;
@property(strong) NSURL *sourceURL;
@property(strong) NSButton *choose, *remove;
@property(strong) NSTextField *heading, *instruction;
@property(strong) NSSegmentedControl *compare;
@property(strong) NSPopUpButton *model, *count, *choices;
@property(strong) NSButton *suggest, *useChoice, *reload;
@property(strong) NSTextView *draft;
@property(strong) NSArray<NSDictionary *> *models;
@property(strong) NSMutableArray<NSString *> *variants;
@property NSInteger selected;
@property BOOL busy, loading;

@end

@implementation Studio
- (NSTextField *)label:(NSString *)title frame:(NSRect)frame {
    NSTextField *v = [NSTextField wrappingLabelWithString:title];
    v.frame = frame;
    [self.window.contentView addSubview:v];
    return v;
}
- (void)applicationDidFinishLaunching:(NSNotification *)note {
    self.window = [[NSWindow alloc] initWithContentRect:NSMakeRect(0,0,1170,550)
        styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskMiniaturizable
        backing:NSBackingStoreBuffered defer:NO];
    self.window.title = @"CortexMux Images";
    self.window.releasedWhenClosed = NO;
    NSView *root = self.window.contentView;
    self.heading=[self label:@"Créer une image" frame:NSMakeRect(24,486,310,35)]; self.heading.font=[NSFont boldSystemFontOfSize:25];
    [self label:@"Mac Studio  ·  Qwen Image 2.1" frame:NSMakeRect(24,460,310,22)].textColor=NSColor.secondaryLabelColor;
    self.choose=[NSButton buttonWithTitle:@"Importer une image…" target:self action:@selector(importImage:)];
    self.choose.frame=NSMakeRect(20,413,213,34);
    self.remove=[NSButton buttonWithTitle:@"Retirer" target:self action:@selector(clearReference:)];
    self.remove.frame=NSMakeRect(236,413,102,34);
    self.remove.enabled=NO;
    [root addSubview:self.choose]; [root addSubview:self.remove];
    self.instruction=[self label:@"Description" frame:NSMakeRect(24,386,310,20)];
    NSScrollView *scroll = [[NSScrollView alloc] initWithFrame:NSMakeRect(24,210,310,170)];
    scroll.hasVerticalScroller=YES;
    self.prompt=[[NSTextView alloc] initWithFrame:NSMakeRect(0,0,290,170)];
    self.prompt.richText=NO;
    self.prompt.font=[NSFont systemFontOfSize:15];
    self.prompt.textContainerInset=NSMakeSize(7,8);
    self.prompt.allowsUndo=YES;
    self.prompt.autoresizingMask=NSViewWidthSizable;
    scroll.documentView=self.prompt;
    [root addSubview:scroll];
    [self label:@"Format" frame:NSMakeRect(24,173,85,20)];
    [self label:@"Étapes" frame:NSMakeRect(24,139,85,20)];
    self.format=[[NSPopUpButton alloc] initWithFrame:NSMakeRect(114,169,220,26) pullsDown:NO];
    [self.format addItemsWithTitles:@[@"512x512",@"768x512",@"512x768",@"768x768",@"1024x1024"]];
    self.steps=[[NSPopUpButton alloc] initWithFrame:NSMakeRect(114,135,220,26) pullsDown:NO];
    [self.steps addItemsWithTitles:@[@"24",@"32",@"40",@"50"]];
    [root addSubview:self.format]; [root addSubview:self.steps];
    self.submit=[NSButton buttonWithTitle:@"Générer directement" target:self action:@selector(generate:)];
    self.submit.frame=NSMakeRect(20,82,318,38);
    self.submit.keyEquivalent=@"\r";
    self.submit.keyEquivalentModifierMask=NSEventModifierFlagCommand;
    [root addSubview:self.submit];
    self.status=[self label:@"Prêt  ·  ⌘ Entrée pour générer" frame:NSMakeRect(24,10,310,62)];
    self.preview=[[NSImageView alloc] initWithFrame:NSMakeRect(688,64,460,465)];
    self.preview.imageScaling=NSImageScaleProportionallyUpOrDown;
    self.preview.imageFrameStyle=NSImageFrameGrayBezel;
    [root addSubview:self.preview];
    self.save=[NSButton buttonWithTitle:@"Enregistrer le PNG…" target:self action:@selector(export:)];
    self.compare=[NSSegmentedControl segmentedControlWithLabels:@[@"Original",@"Résultat"] trackingMode:NSSegmentSwitchTrackingSelectOne target:self action:@selector(compareImage:)];
    self.compare.frame=NSMakeRect(688,20,216,32);
    self.compare.hidden=YES;
    [root addSubview:self.compare];
    self.save.frame=NSMakeRect(924,18,224,34); self.save.enabled=NO;
    [root addSubview:self.save];
    [self setupIdeas];
    [self.window center]; [self.window makeKeyAndOrderFront:nil]; [self.window makeFirstResponder:self.prompt];
    [NSApp activateIgnoringOtherApps:YES];
}
- (void)setupIdeas {
    NSView *root=self.window.contentView;
    [self label:@"Assistant de rédaction" frame:NSMakeRect(357,492,310,28)].font=[NSFont boldSystemFontOfSize:20];
    self.model=[[NSPopUpButton alloc] initWithFrame:NSMakeRect(354,454,272,30) pullsDown:NO];
    self.reload=[NSButton buttonWithTitle:@"↻" target:self action:@selector(loadModels:)];
    self.reload.toolTip=@"Actualiser le catalogue du Studio";
    self.reload.frame=NSMakeRect(628,453,42,32);
    [self label:@"Propositions" frame:NSMakeRect(357,416,100,22)];
    self.count=[[NSPopUpButton alloc] initWithFrame:NSMakeRect(453,412,62,28) pullsDown:NO];
    [self.count addItemsWithTitles:@[@"1",@"2",@"3",@"4",@"5"]];
    [self.count selectItemAtIndex:2];
    for (NSPopUpButton *menu in @[self.count,self.model]) {
        menu.target=self; menu.action=@selector(resetIdeas:);
    }
    self.suggest=[NSButton buttonWithTitle:@"Proposer" target:self action:@selector(suggest:)];
    self.suggest.frame=NSMakeRect(519,410,151,34);
    self.choices=[[NSPopUpButton alloc] initWithFrame:NSMakeRect(354,358,316,32) pullsDown:NO];
    self.choices.target=self; self.choices.action=@selector(selectIdea:);
    [self label:@"Prompt sélectionné · modifiable" frame:NSMakeRect(357,329,310,22)];
    NSScrollView *scroll=[[NSScrollView alloc] initWithFrame:NSMakeRect(357,134,310,191)];
    scroll.hasVerticalScroller=YES;
    self.draft=[[NSTextView alloc] initWithFrame:NSMakeRect(0,0,290,191)];
    self.draft.richText=NO;
    self.draft.font=[NSFont systemFontOfSize:14];
    self.draft.textContainerInset=NSMakeSize(7,8);
    self.draft.autoresizingMask=NSViewWidthSizable;
    self.draft.allowsUndo=YES;
    scroll.documentView=self.draft;
    self.useChoice=[NSButton buttonWithTitle:@"Générer avec cette proposition" target:self action:@selector(generate:)];
    self.useChoice.frame=NSMakeRect(353,82,318,38);
    for (NSView *view in @[self.model,self.reload,self.count,self.suggest,self.choices,scroll,self.useChoice]) [root addSubview:view];
    [self label:@"Seul le texte est envoyé à l’assistant. L’image est traitée par Qwen Image." frame:NSMakeRect(357,10,310,62)].textColor=NSColor.secondaryLabelColor;
    self.prompt.delegate=self;
    [self loadModels:nil];
}
- (void)setWorking:(BOOL)busy {
    self.busy=busy;
    self.prompt.editable=!busy;
    self.choose.enabled=self.submit.enabled=!busy;
    self.remove.enabled=!busy && self.reference!=nil;
    self.reload.enabled=!busy && !self.loading;
    self.model.enabled=self.count.enabled=self.suggest.enabled=self.reload.enabled && self.models.count>0;
    self.draft.editable=self.useChoice.enabled=self.choices.enabled=!busy && self.variants.count>0;
    self.submit.keyEquivalent=self.variants.count?@"":@"\r";
    self.useChoice.keyEquivalent=self.variants.count?@"\r":@"";
    self.useChoice.keyEquivalentModifierMask=self.submit.keyEquivalentModifierMask=NSEventModifierFlagCommand;
}
- (void)resetIdeas:(id)sender {
    self.variants=nil;
    self.selected=-1;
    self.draft.string=@"";
    [self.draft.undoManager removeAllActionsWithTarget:self.draft];
    [self.choices removeAllItems];
    [self.choices addItemWithTitle:@"Aucune proposition"];
    [self setWorking:self.busy];
}
- (void)textDidChange:(NSNotification *)note {
    if (self.variants.count) [self resetIdeas:nil];
}
- (void)loadModels:(id)sender {
    NSString *previous=self.model.selectedItem.representedObject[@"id"] ?: @"gemma-uncensored";
    self.loading=YES;
    [self resetIdeas:nil];
    [self.model removeAllItems];
    [self.model addItemWithTitle:@"Connexion au Studio…"];
    [self runScript:@"Ideas" input:[@"{\"action\":\"models\"}" dataUsingEncoding:NSUTF8StringEncoding] completion:^(int code,NSData *bytes) {
        self.loading=NO;
        self.models=code==0 ? [NSJSONSerialization JSONObjectWithData:bytes options:0 error:nil] : nil;
        [self.model removeAllItems];
        NSDictionary *names=@{@"gemma-uncensored":@"Gemma 4 · Uncensored 31B",@"gemma":@"Gemma 4 · 31B",@"qwen":@"Qwen 4 · 35B",@"inkling":@"Inkling 2 Mini"};
        for (NSDictionary *row in self.models) {
            NSString *alias=row[@"id"];
            [self.model addItemWithTitle:names[alias] ?: alias];
            self.model.lastItem.representedObject=row;
            self.model.lastItem.toolTip=row[@"physical_model"];
            if ([previous isEqualToString:alias]) [self.model selectItem:self.model.lastItem];
        }
        if (!self.models.count) [self.model addItemWithTitle:@"Indisponible · actualiser"];
        [self setWorking:self.busy];
    }];
}
- (void)selectIdea:(id)sender {
    if (self.selected>=0) self.variants[self.selected]=self.draft.string;
    self.selected=self.choices.indexOfSelectedItem;
    self.draft.string=self.variants[self.selected];
    [self.draft scrollRangeToVisible:NSMakeRange(0,0)];
}
- (void)suggest:(id)sender {
    NSString *text=[self.prompt.string stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
    if (!text.length || text.length>4000) { self.status.stringValue=@"Saisissez entre 1 et 4 000 caractères.";return; }
    NSDictionary *model=self.model.selectedItem.representedObject;
    if (!model || self.busy) return;
    NSDictionary *body=@{@"model":model[@"id"],@"binding_id":model[@"binding_id"],@"count":@(self.count.titleOfSelectedItem.integerValue),@"prompt":text,@"edit":@(self.reference!=nil)};
    [self setWorking:YES];
    self.status.stringValue=@"Rédaction des propositions sur le Studio…";
    [self runScript:@"Ideas" input:[NSJSONSerialization dataWithJSONObject:body options:0 error:nil] completion:^(int code,NSData *data) {
        NSArray *items=code==0 ? [NSJSONSerialization JSONObjectWithData:data options:0 error:nil] : nil;
        if (items.count) {
            [self resetIdeas:nil];
            self.variants=[items mutableCopy];
            [self.choices removeAllItems];
            for (NSString *item in items) {
                NSString *start=[item substringWithRange:[item rangeOfComposedCharacterSequencesForRange:NSMakeRange(0,MIN(item.length,34))]];
                [self.choices addItemWithTitle:[NSString stringWithFormat:@"%ld · %@%@",(long)self.choices.numberOfItems+1,start,item.length>start.length?@"…":@""]];
                self.choices.lastItem.toolTip=item;
            }
            [self.choices selectItemAtIndex:0]; [self selectIdea:nil];
            self.status.stringValue=@"Choisissez une proposition, puis validez avec ⌘ Entrée.";
        } else {
            self.status.stringValue=@{@3:@"Authentification refusée.",@4:@"Studio occupé ou mémoire insuffisante.",@5:@"Propositions non conformes. Réessayez.",@6:@"Catalogue modifié. Actualisez avec ↻."}[@(code)] ?: @"Assistant indisponible. Vérifiez le tunnel.";
        }
        [self setWorking:NO];
    }];
}
- (void)compareImage:(id)sender {
    NSData *data=self.compare.selectedSegment==0 ? self.reference : self.png;
    self.preview.image=data ? [[NSImage alloc] initWithData:data] : nil;
}
- (void)useReference:(NSData *)data url:(NSURL *)url {
    [self resetIdeas:nil];
    if (data) { self.png=nil; self.save.enabled=NO; }
    self.reference=data; self.sourceURL=url;
    self.remove.enabled=data!=nil;
    self.heading.stringValue=data ? @"Retoucher une image" : @"Créer une image";
    self.instruction.stringValue=data ? @"Décrivez les modifications" : @"Description";
    self.submit.title=data ? @"Retoucher directement" : @"Générer directement";
    self.useChoice.title=data ? @"Retoucher avec cette proposition" : @"Générer avec cette proposition";
    self.choose.title=data ? @"Changer d’image…" : @"Importer une image…";
    self.compare.hidden=data==nil || self.png==nil;
    self.compare.selectedSegment=data ? 0 : 1;
    [self compareImage:nil];
    self.status.stringValue=data ? url.lastPathComponent : @"Prêt à générer";
    [self.window makeFirstResponder:self.prompt];
}
- (void)clearReference:(id)sender {
    [self useReference:nil url:nil];
}
- (void)importImage:(id)sender {
    NSOpenPanel *panel=NSOpenPanel.openPanel;
    panel.allowedContentTypes=@[UTTypePNG,UTTypeJPEG,UTTypeHEIC];
    panel.allowsMultipleSelection=NO;
    panel.canChooseDirectories=NO;
    if (self.png) {
        NSAlert *alert=[NSAlert new];
        alert.messageText=@"Remplacer le résultat actuel ?";
        alert.informativeText=@"Enregistrez le PNG avant de continuer si vous souhaitez le conserver.";
        [alert addButtonWithTitle:@"Continuer"];
        [alert addButtonWithTitle:@"Annuler"];
        if ([alert runModal]!=NSAlertFirstButtonReturn) return;
    }
    if ([panel runModal]!=NSModalResponseOK) return;
    [self loadImage:panel.URL];
}
- (void)loadImage:(NSURL *)url {
    CGImageSourceRef src=CGImageSourceCreateWithURL((__bridge CFURLRef)url,NULL);
    if (!src) { self.status.stringValue=@"Impossible de lire cette image."; return; }
    NSDictionary *options=@{(__bridge NSString *)kCGImageSourceCreateThumbnailFromImageAlways:@YES,
                            (__bridge NSString *)kCGImageSourceCreateThumbnailWithTransform:@YES,
                            (__bridge NSString *)kCGImageSourceThumbnailMaxPixelSize:@1216};
    CGImageRef photo=CGImageSourceGetCount(src)==1 ?
        CGImageSourceCreateThumbnailAtIndex(src,0,(__bridge CFDictionaryRef)options) : NULL;
    CFRelease(src);
    if (!photo) { self.status.stringValue=@"Choisissez une image fixe PNG, JPEG ou HEIC."; return; }
    CGFloat ratio=(CGFloat)CGImageGetWidth(photo)/CGImageGetHeight(photo);
    NSBitmapImageRep *bitmap=[[NSBitmapImageRep alloc] initWithCGImage:photo];
    CGImageRelease(photo);
    NSData *data=[bitmap representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
    if (!data.length || data.length>6291456) {self.status.stringValue=@"Image trop volumineuse après conversion.";return;}
    [self.format selectItemWithTitle:ratio>1.2 ? @"768x512" : (ratio<0.83 ? @"512x768" : @"512x512")];
    [self useReference:data url:url];
}
- (void)generate:(id)sender {
    NSString *text=[(sender==self.useChoice ? self.draft.string : self.prompt.string) stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
    if (!text.length || text.length>4000) {self.status.stringValue=@"Saisissez entre 1 et 4 000 caractères."; return;}
    NSMutableDictionary *body=[@{@"prompt":text,@"size":self.format.titleOfSelectedItem,@"steps":@(self.steps.titleOfSelectedItem.integerValue)} mutableCopy];
    if (self.reference) body[@"image_base64"]=[self.reference base64EncodedStringWithOptions:0];
    NSData *request=[NSJSONSerialization dataWithJSONObject:body options:0 error:nil];
    [self setWorking:YES];
    self.submit.enabled=NO; self.status.stringValue=@"En attente ou en génération sur le Studio…";
    [self runScript:@"Render" input:request completion:^(int code, NSData *bytes) {
            [self setWorking:NO];
            NSImage *image=bytes.length?[[NSImage alloc] initWithData:bytes]:nil;
            if (code==0 && image) {
                self.compare.hidden=self.reference==nil; self.compare.selectedSegment=1; self.png=bytes; self.preview.image=image; self.save.enabled=YES; self.status.stringValue=@"Image prête.";
            } else {
                self.status.stringValue=@{@2:@"Description ou paramètres invalides.",@3:@"Authentification refusée.",@4:@"Studio occupé ou mémoire insuffisante."}[@(code)] ?: @"Échec de génération. Vérifiez la CLI et le tunnel SSH.";
            }
    }];
}
- (void)runScript:(NSString *)script input:(NSData *)request completion:(void (^)(int,NSData *))done {
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED,0), ^{
        NSTask *task=[NSTask new];
        task.executableURL=[NSURL fileURLWithPath:[NSHomeDirectory() stringByAppendingPathComponent:@".local/share/uv/tools/cortexmux/bin/python"]];
        task.arguments=@[@"-I",@"-B",[NSBundle.mainBundle pathForResource:script ofType:@"py"]];
        NSPipe *input=[NSPipe pipe], *output=[NSPipe pipe];
        task.standardInput=input; task.standardOutput=output; task.standardError=NSFileHandle.fileHandleWithNullDevice;
        NSData *bytes=nil; int code=1;
        if ([task launchAndReturnError:nil]) {
            [input.fileHandleForWriting writeData:request error:nil]; [input.fileHandleForWriting closeFile];
            bytes=[output.fileHandleForReading readDataToEndOfFile]; [task waitUntilExit]; code=task.terminationStatus;
        }
        dispatch_async(dispatch_get_main_queue(), ^{
            done(code,bytes);
        });
    });
}
- (void)export:(id)sender {
    NSSavePanel *panel=NSSavePanel.savePanel; panel.allowedContentTypes=@[UTTypePNG]; panel.nameFieldStringValue=self.reference ? @"CortexMux-retouche.png" : @"CortexMux.png";
    if ([panel runModal]==NSModalResponseOK) {
        if (self.sourceURL && [panel.URL.URLByResolvingSymlinksInPath.path caseInsensitiveCompare:self.sourceURL.URLByResolvingSymlinksInPath.path]==NSOrderedSame) {
            self.status.stringValue=@"Choisissez un autre nom pour préserver l’original."; return;
        }
        self.status.stringValue=[self.png writeToURL:panel.URL atomically:YES]?@"Image enregistrée.":@"Échec de l’enregistrement.";
    }
}
- (BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication *)app {return YES;}
@end

int main(void) {
    @autoreleasepool {
        NSApplication *app=NSApplication.sharedApplication;
        [app setActivationPolicy:NSApplicationActivationPolicyRegular];
        NSMenu *bar=[NSMenu new]; app.mainMenu=bar;
        for (NSString *title in @[@"CortexMux Images",@"Édition"]) {
            NSMenuItem *entry=[bar addItemWithTitle:title action:nil keyEquivalent:@""];
            entry.submenu=[[NSMenu alloc] initWithTitle:title];
        }
        [bar.itemArray[0].submenu addItemWithTitle:@"Quitter" action:@selector(terminate:) keyEquivalent:@"q"];
        NSMenu *edit=bar.itemArray[1].submenu;
        [edit addItemWithTitle:@"Annuler" action:@selector(undo:) keyEquivalent:@"z"];
        [edit addItemWithTitle:@"Couper" action:@selector(cut:) keyEquivalent:@"x"];
        [edit addItemWithTitle:@"Copier" action:@selector(copy:) keyEquivalent:@"c"];
        [edit addItemWithTitle:@"Coller" action:@selector(paste:) keyEquivalent:@"v"];
        [edit addItemWithTitle:@"Tout sélectionner" action:@selector(selectAll:) keyEquivalent:@"a"];
        Studio *studio=[Studio new]; app.delegate=studio; [app run];
    }
}
