# Stop before cleanup/write, including on a preview server rebuild.
Jekyll::Hooks.register :site, :post_render do |site|
  if Jekyll::Commands::Doctor.conflicting_urls(site)
    raise Jekyll::Errors::FatalException, "Conflicting Jekyll destinations (see source paths above)"
  end
end
