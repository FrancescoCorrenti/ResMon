fn main() {
    embed_resource::compile("assets/sidereswatcher.rc", embed_resource::NONE).manifest_optional().unwrap();
}
