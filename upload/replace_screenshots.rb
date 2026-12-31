# Replaces the screenshots of every language with the rendered set, then proves it.
#
#   bundle exec ruby <kit>/upload/replace_screenshots.rb <project>            # only shows what would change
#   bundle exec ruby <kit>/upload/replace_screenshots.rb <project> --apply    # deletes the old ones, uploads, orders
#   bundle exec ruby <kit>/upload/replace_screenshots.rb <project> --audit    # compares the store with your files
#   options: --devices iphone69,ipad13   --only de-DE,ja
#
# Why not deliver's `overwrite_screenshots`: that empties EVERY language first. This works set by set, skips what is
# already right (so a broken run is simply started again) and touches nothing but screenshots.
# Safety: the app must match media.json "app": bundle_id, and "app_id" when you add it (the number in the app's
# App Store Connect address). The version must still be editable. --apply needs the owner's explicit yes.
require "digest"
require_relative "asc"

TYPES = { "iphone69" => ["APP_IPHONE_67", [1320, 2868]], "ipad13" => ["APP_IPAD_PRO_3GEN_129", [2064, 2752]] }.freeze
EDITABLE = %w[PREPARE_FOR_SUBMISSION DEVELOPER_REJECTED REJECTED METADATA_REJECTED INVALID_BINARY].freeze

project = ARGV[0]
abort("usage: replace_screenshots.rb <project> [--apply | --audit] [--devices iphone69] [--only de-DE,ja]") if project.nil? || project.start_with?("--")
value = ->(name) { i = ARGV.index(name) and ARGV[i + 1].to_s.split(",") }
apply, audit = ARGV.include?("--apply"), ARGV.include?("--audit")
cfg = ASC.config(project)
base = File.join(cfg["_dir"], cfg.fetch("out_dir", "out"), "screenshots")
devices = value.call("--devices") || (cfg["devices"] || ["iphone69"]) & TYPES.keys
only = value.call("--only")

# Every file is checked before anything is sent: a missing or wrong-sized page stops the run here.
jobs = cfg.fetch("store_locales").flat_map do |text_locale, store_locales|
  devices.flat_map do |device|
    type, size = TYPES.fetch(device) { abort("unknown device #{device}") }
    files = (1..cfg.fetch("slides").size).map { |n| File.join(base, device, text_locale, format("%02d.png", n)) }
    files.each do |f|
      abort("missing #{f} (render it: kit.py shots)") unless File.file?(f)
      abort("wrong size #{f}") unless File.binread(f, 8, 16).unpack("N2") == size
    end
    store_locales.map { |locale| [locale, type, files] }
  end
end
jobs.select! { |locale, _, _| only.include?(locale) } if only

ASC.login
app, version = ASC.edit_version(cfg)
wrong = cfg.dig("app", "app_id") && cfg.dig("app", "app_id").to_s != app.id
abort("wrong app: #{app.name} #{app.bundle_id} #{app.id}") if wrong
puts "#{app.name} | #{app.bundle_id} | #{app.id} | version #{version.version_string} #{version.app_store_state}"
abort("this version cannot be edited") if apply && !EDITABLE.include?(version.app_store_state)
store = version.get_app_store_version_localizations.to_h { |l| [l.locale, l] }
missing = jobs.map(&:first).uniq - store.keys
abort("open these languages in App Store Connect first: #{missing.join(", ")}") unless missing.empty?
empty = store.keys - jobs.map(&:first)
puts "languages in the store without a set in store_locales: #{empty.join(", ")}" unless empty.empty? || only

done = ->(shot) { shot.asset_delivery_state && shot.asset_delivery_state["state"] == "COMPLETE" }
queue, failed, good = Queue.new, Queue.new, Queue.new
jobs.each { |j| queue << j }
Array.new(3) do
  Thread.new do
    while (job = (queue.pop(true) rescue nil))
      locale, type, files = job
      begin
        sums = files.map { |f| Digest::MD5.file(f).hexdigest }
        set = store[locale].get_app_screenshot_sets(includes: "appScreenshots").find { |s| s.screenshot_display_type == type }
        old = set ? (set.app_screenshots || []) : []
        if old.map(&:source_file_checksum) == sums && old.all?(&done)
          good << job
          puts "#{locale} #{type}: right" if apply
          next
        end
        if audit
          raise "#{old.size} pictures, not the rendered set in the rendered order"
        elsif !apply
          puts "#{locale} #{type}: #{old.size} -> #{files.size}"
          next
        end
        set ||= store[locale].create_app_screenshot_set(attributes: { screenshotDisplayType: type })
        keep = {}
        old.each do |s|
          sum = s.source_file_checksum
          sums.include?(sum) && !keep[sum] && done.call(s) ? keep[sum] = s.id : s.delete!
        end
        files.zip(sums).each { |f, sum| keep[sum] ||= set.upload_screenshot(path: f, wait_for_processing: false).id }
        set.reorder_screenshots(app_screenshot_ids: sums.map { |sum| keep[sum] })
        puts "#{locale} #{type}: #{files.size} uploaded"
      rescue StandardError => e
        failed << "#{locale} #{type}"
        warn "#{locale} #{type}: #{e.message}"
      end
    end
  end
end.each(&:join)
puts "#{good.size}/#{jobs.size} sets are already exactly the rendered files, in order"
abort("not right: #{Array.new(failed.size) { failed.pop }.sort.join(", ")}") unless failed.empty?
puts "now wait a minute and run --audit" if apply
