fn main() {
    embed_resource::compile("assets/resmon.rc", embed_resource::NONE).manifest_optional().unwrap();
}
