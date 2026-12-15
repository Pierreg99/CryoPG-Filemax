//! Read-only reference core. Not an OS sandbox; concurrent path changes can race checks.
use std::{fs, io, path::{Component, Path, PathBuf}};

pub const CONTRACT_VERSION: &str = "1.0";
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Kind { Directory, File, Symlink, Other }
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Entry { pub path: PathBuf, pub kind: Kind, pub size: Option<u64> }
#[derive(Debug, PartialEq, Eq)]
pub struct SearchResult { pub matches: Vec<Entry>, pub scanned: usize, pub complete: bool }
pub struct Explorer { root: PathBuf }
fn invalid(message: &str) -> io::Error { io::Error::new(io::ErrorKind::InvalidInput, message) }
fn check_limit(limit: usize) -> io::Result<()> {
    if !(1..=10_000).contains(&limit) { return Err(invalid("invalid result limit")); }
    Ok(())
}
impl Explorer {
    pub fn new(root: impl AsRef<Path>) -> io::Result<Self> {
        let root = root.as_ref().canonicalize()?;
        if !root.is_dir() { return Err(invalid("root is not a directory")); }
        Ok(Self { root })
    }
    fn directory(&self, path: &Path) -> io::Result<PathBuf> {
        let mut current = self.root.clone();
        for part in path.components() {
            match part {
                Component::CurDir => {},
                Component::Normal(name) => {
                    current.push(name);
                    let meta = fs::symlink_metadata(&current)?;
                    if meta.file_type().is_symlink() || !meta.is_dir() { return Err(invalid("not a plain directory")); }
                    #[cfg(windows)]
                    {
                        use std::os::windows::fs::MetadataExt;
                        if meta.file_attributes() & 0x400 != 0 { return Err(invalid("reparse point")); }
                    }
                },
                _ => return Err(invalid("root-relative path required")),
            }
        }
        let resolved = current.canonicalize()?;
        if !resolved.starts_with(&self.root) { return Err(invalid("outside root")); }
        Ok(resolved)
    }
    fn record(&self, path: &Path) -> io::Result<Entry> {
        let meta = fs::symlink_metadata(path)?;
        let ty = meta.file_type();
        #[cfg(windows)]
        let link = { use std::os::windows::fs::MetadataExt; ty.is_symlink() || meta.file_attributes() & 0x400 != 0 };
        #[cfg(not(windows))]
        let link = ty.is_symlink();
        let kind = if link { Kind::Symlink } else if ty.is_dir() { Kind::Directory } else if ty.is_file() { Kind::File } else { Kind::Other };
        let size = if kind == Kind::File { Some(meta.len()) } else { None };
        let path = path.strip_prefix(&self.root).map_err(|_| invalid("outside root"))?.to_path_buf();
        Ok(Entry { path, kind, size })
    }
    pub fn list(&self, relative: &Path, limit: usize) -> io::Result<Vec<Entry>> {
        check_limit(limit)?;
        let mut entries = Vec::new();
        for item in fs::read_dir(self.directory(relative)?)?.take(limit) {
            entries.push(self.record(&item?.path())?);
        }
        entries.sort_by(|a,b| (a.kind != Kind::Directory, &a.path).cmp(&(b.kind != Kind::Directory, &b.path)));
        Ok(entries)
    }
    pub fn search(&self, relative: &Path, query: &str, limit: usize, scan_budget: usize) -> io::Result<SearchResult> {
        check_limit(limit)?;
        if query.trim().is_empty() || !(1..=100_000).contains(&scan_budget) { return Err(invalid("invalid query or scan budget")); }
        let query = query.to_ascii_lowercase();
        let mut pending = vec![self.directory(relative)?];
        let mut result = SearchResult { matches: vec![], scanned: 0, complete: false };
        while let Some(dir) = pending.pop() {
            let rel = dir.strip_prefix(&self.root).map_err(|_| invalid("outside root"))?;
            for item in fs::read_dir(self.directory(rel)?)? {
                if result.scanned >= scan_budget { return Ok(result); }
                let item = item?;
                result.scanned += 1;
                let entry = self.record(&item.path())?;
                if entry.kind == Kind::Directory { pending.push(item.path()); }
                if item.file_name().to_string_lossy().to_ascii_lowercase().contains(&query) {
                    result.matches.push(entry);
                    if result.matches.len() >= limit { return Ok(result); }
                }
            }
        }
        result.complete = true;
        Ok(result)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::{AtomicU64, Ordering};
    static ID: AtomicU64 = AtomicU64::new(0);
    struct Fixture(PathBuf);
    impl Fixture {
        fn new() -> Self {
            let stamp = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_nanos();
            let path = std::env::temp_dir().join(format!("filemaxa-{}-{}-{}", std::process::id(), stamp, ID.fetch_add(1, Ordering::Relaxed)));
            fs::create_dir(&path).unwrap();
            fs::create_dir(path.join("docs")).unwrap();
            fs::write(path.join("docs/ReadMe.txt"), b"hello").unwrap();
            fs::write(path.join("file.bin"), b"123").unwrap();
            Self(path)
        }
    }
    impl Drop for Fixture { fn drop(&mut self) { let _ = fs::remove_dir_all(&self.0); } }
    #[test] fn list_and_size() {
        let f = Fixture::new(); let e = Explorer::new(&f.0).unwrap();
        let rows = e.list(Path::new("."), 100).unwrap();
        assert_eq!(rows.len(), 2); assert_eq!(rows[0].kind, Kind::Directory);
        assert_eq!(e.list(Path::new("docs"), 100).unwrap()[0].size, Some(5));
    }
    #[test] fn search_and_budget() {
        let f = Fixture::new(); let e = Explorer::new(&f.0).unwrap();
        let result = e.search(Path::new("."), "readme", 100, 100).unwrap();
        assert!(result.complete); assert_eq!(result.matches[0].path, PathBuf::from("docs/ReadMe.txt"));
        assert!(!e.search(Path::new("."), "missing", 100, 1).unwrap().complete);
    }
    #[test] fn rejects_invalid_inputs() {
        let f = Fixture::new(); let e = Explorer::new(&f.0).unwrap();
        assert!(e.list(Path::new("../"), 10).is_err()); assert!(e.list(&f.0, 10).is_err());
        assert!(e.list(Path::new("."), 0).is_err()); assert!(e.search(Path::new("."), " ", 10, 10).is_err());
        assert!(e.search(Path::new("."), "a", 10, 0).is_err());
    }
    #[cfg(unix)]
    #[test] fn rejects_symlink_navigation() {
        let f = Fixture::new(); let outside = Fixture::new();
        fs::write(outside.0.join("secret.txt"), b"secret").unwrap();
        std::os::unix::fs::symlink(&outside.0, f.0.join("link")).unwrap();
        let e = Explorer::new(&f.0).unwrap();
        assert!(e.list(Path::new("link"), 100).is_err());
        assert!(e.search(Path::new("."), "secret", 100, 100).unwrap().matches.is_empty());
    }
}
