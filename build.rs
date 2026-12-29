fn main() {
    #[cfg(windows)]
    {
        let mut res = winres::WindowsResource::new();
        res.set_icon("assets/cat_app.ico");
        res.set("ProductName", "LazyDocker Control");
        res.set("FileDescription", "LazyDocker Control - Local Docker Management Panel");
        res.set("InternalName", "lazydocker-control");
        res.set("OriginalFilename", "lazydocker-control.exe");
        res.set("LegalCopyright", "LazyDocker Control");
        res.set("ProductVersion", "3.0.0");
        res.set("FileVersion", "3.0.0");
        if let Err(e) = res.compile() {
            println!("cargo:warning=Failed to embed Windows icon resource: {e}");
        }
    }
}
